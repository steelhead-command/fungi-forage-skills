"""The stand look built on the Spruce and moss pano method (Art/forest/f1-pano/crisp_forest_pano.py, 26-27 Oct 2026),
not the quick kit (round 0 scored 2/10: clay trees, flat green ground, blobby logs). stand_scene.build calls build() here.

Copied from crisp_forest_pano.py with attribution (that script builds its scene at import time, so it cannot be
imported): the ground (rows that widen with distance, broad + hummock + cushion + lump relief, mounds at trunk feet,
`relief` / `litter` attributes), moss_mat (two mosses, cushion beads, hollows, hummock tops, velvet, AO, litter mix),
bark_mat's streak + lichen structure, the lathe trunks (taper, root flare, wobble), root flares diving into the moss,
twig whorls, crowns as clay lathes with dithered crown gaps (dappled sun), bilberry / lingonberry / grass / cone /
birch-leaf prototypes instanced on a jittered grid in noise patches, the stump, the fallen-branch rule for logs, the
day light (SUN 4.6 from the upper left a little in front, cool fill, world #B9C9C0 0.78) and the ground-dense fog
box (0.010, scale height 9 m, none in the near 2.5 m).
Kept from the game / the skill: the stand layout (the game's trees, logs, stumps, props at their places, fill trees
only > 11 m from the stand middle), the hunt camera, the Nordic species rows (species.py tells: Scots pine bare trunk,
orange upper bark, grey-brown plates below, domed crown, needles in pairs; silver birch narrow, white bark, black and
rugged at the base with dark fissures). New here [p]: heather sprigs, needle-pair litter mats, floor twigs, the pine
and birch barks, pine / birch crowns, log moss cushions and broken ends.
Every size, count, hex, density and light number is a drawing choice [p]."""
import math
import os
import random
import sys

import numpy as np

import ffs_common as fc
import forest_lib as fl
from species import SPECIES

sys.path.insert(0, fc.BLENDER_RENDER)          # pr_scatter (clay_kit.instances)
bpy, ck = fl.bpy, fl.ck
_n, _m, hexc = fl._n, fl._m, fl.hexc
Acc, tube, lathe, ellipsoid, leaf_mesh, frame, xform = fl.Acc, fl.tube, fl.lathe, fl.ellipsoid, fl.leaf_mesh, fl.frame, fl.xform
mixc, ramp01, attr_node, principled, softplus = fl.mixc, fl.ramp01, fl.attr_node, fl.principled, fl.softplus
NZ = [fl.Noise2(100 + i) for i in range(16)]
CAM_XY = (0.0, -0.33)
_LK = {}            # the ground's LOOK row for this build (add_tree / prototypes read the r4 drawing numbers) [p]

# per maps.json `ground` [p all]. conifer = the Spruce and moss numbers unchanged.
LOOK = dict(
    conifer=dict(broad=0.30, slope=0.05, hum=0.30, cush=0.11, tmound=(0.10, 0.5), duff_cut=0.56,
                 moss=("#7F9E33", "#BFD44C", "#CFDA5E", "#C9C95A"), hollow="#3F5A1E", top="#D8E46C", velvet=0.35, sheen=1.0,
                 duff=("#5E4430", "#7E5C3D"), shrub_cut=0.02, duff_shrub=0.0, heather=9.0, lingon=0.45, grass=0.5,
                 fill_w={}, spacing=2.25, cone_k=1.0, leaf_p=0.22, needle_p=0.0),
    # pine_ridge round 1: Luke's 8 photos (moss carpet, twigs, cones, needle bits) + pine_ridge photos (orange needle
    # duff, a low dwarf-shrub carpet): flatter, drier floor than the spruce hummocks, ~35-40 % needle duff, shrubs
    # thinner on the duff; the moss a touch less lime than Spruce and moss
    # round 2 (critic 3/10): moss toward #5E6B35 (sat -25 %, value -15 %), almost no velvet / sheen, duff edges broken,
    # fill spacing 4.0 m clumped (~600-900 stems/ha asked), fog thinner and cooler
    pine=dict(broad=0.16, slope=0.04, hum=0.13, cush=0.06, tmound=(0.06, 0.35), duff_cut=0.12,
              moss=("#56662A", "#76863A", "#848F48", "#7C7C46"), hollow="#2E3A16", top="#8E9A50", velvet=0.06, sheen=0.2,
              velvet_col="#B4BC84", duff=("#6E4A2E", "#9A6840"), duff_break=0.35, shrub_cut=-0.08, duff_shrub=0.65,
              heather=0.5, lingon=-0.45, grass=0.35, fill_w={"scots_pine": 1.0, "silver_birch": 0.3}, spacing=4.0, clump=0.6,
              cone_k=0.45, cone_r=0.8, leaf_p=0.07, needle_p=0.9, needle_grid=(0.08, 16.0), twig_sink=0.006,
              fog=(0.006, "#D2DADD"),
              # round 3 (gate): floor, pine bark, pine crowns and the logs' plates from photos (no Voronoi / cells) [p]
              photo="pine_ridge/look/rounds/r3_gate/tex", photo_mixed=0.8, photo_sorrel=0.45, photo_sat=1.05, photo_val=0.9, moss_sat=1.3, moss_val=0.8, needle_warm=0.6,
              bark_warm=0.65, bark_val=1.6, crown_val=0.95),
)
LOOK["pine"].update(
              # round 4 (critics 5 + 4/10): clear sun, thin fog, blue-white sky; no wood sorrel; small dark bilberry,
              # more heather + lingonberry, Cladonia lichen on open ground; ~45 % fewer, more varied fill stems; birch
              # rarer; rolling far ground; pine orange from a fixed 3-5 m; patchy fine log moss [p all]
              r4=True, photo_sorrel=0.0, fog=(0.0042, "#C9D6E0"), sun=((-0.75, -0.35, 0.50), 6.2, (1.0, 0.86, 0.66)),
              fill_k=0.5, world=("#A9C3DD", 0.95), exposure=0.35, fog_far=0.018, birch_zb=(0.55, 0.65), log_val=1.6,
              broad=0.42, fill_w={"scots_pine": 1.0, "silver_birch": 0.15}, spacing=5.5, fill_r=(0.075, 0.23),
              heather=0.3, heather_mix=0.12, lingon=-0.35, lichen=0.10, grass=0.25,
              bil_leaf=(0.013, 0.02), crown_zb=(9.5, 13.0), crown_zt=(15.5, 19.5), crown_val=0.72, bark_warm=0.8,
              log_moss_tile=0.45)
LOOK["pine"].update(
              # round 5 (critics 4 + 4/10): solid needle-tuft crowns (no photo-alpha lattice), lower on ~40 % of pines,
              # crown pads; no far white birch poles; near log seam buried + log lower; a dense far trunk band into a
              # thicker far haze; orange bark by tall flame noise per tree 2-10 m, flaky, darker plates below; deeper
              # shade; lichen cream-grey mats; heather olive / purple-brown; litter greyer; moss less lime [p all]
              r5=True, crown_low_p=0.4, crown_zb_low=(6.5, 9.0), far_spacing=3.0, far_y=34.0, birch_max=26.0,
              birch_zb=(0.38, 0.5), log_up=0.42, log_val=1.4, fog_far=0.028, fill_k=0.3, exposure=0.42,
              sun=((-0.75, -0.35, 0.50), 6.8, (1.0, 0.86, 0.66)), moss_sat=1.1, needle_warm=0.35, bark_val=1.35)
# birch_slope round 1 (30 Oct): silver birch with Norway spruce on a slope; birch-leaf litter, grass, moss, bilberry.
# Built on the pano method + the pine_ridge r3-r5 photo route. Textures (use:texture only): Luke's luke_1030 moss /
# mixed floor, the PD birch_slope eye_level_04 floor strip (birch-leaf / twig litter) and the CC0 ground_closeup_02
# birch trunk (white bark with lenticels; the dark rugged base from its right edge). Spruce = the pano's tiered
# drooping-skirt crown and dense dead twig whorls (species.py tell: lower branches drooping). [p all]
LOOK["birch"] = dict(LOOK["pine"])
LOOK["birch"].update(
    broad=0.30, slope=0.12, hum=0.15, cush=0.06, tmound=(0.06, 0.35), duff_cut=0.02, duff_break=0.35,
    shrub_cut=0.05, duff_shrub=0.45, heather=0.95, heather_mix=0.0, lingon=-0.55, lichen=0.0, grass=0.85,
    fill_w={"silver_birch": 1.0, "norway_spruce": 0.35}, spacing=3.2, clump=0.4, fill_r=(0.07, 0.19),
    cone_k=1.0, cone_r=1.0, leaf_p=0.75, leaf_grid=0.13, needle_p=0.0,
    photo="birch_slope/look/rounds/r1_gate/tex", photo_mixed=0.55, photo_sorrel=0.0, moss_sat=1.15, moss_val=0.8,
    litter_key="litter", litter_tile=(0.8, 0.8), litter_tint="#F2C49A", needle_warm=0.25, birch_photo=True, birch_val=0.78,
    fog=(0.0045, "#CBD8E0"), fog_far=0.022, sun=((-0.75, -0.35, 0.50), 6.4, (1.0, 0.88, 0.70)), fill_k=0.4,
    world=("#A9C3DD", 0.95), exposure=0.35, birch_zb=(0.40, 0.52), log_val=1.3,
    far_w={"silver_birch": 1.0, "norway_spruce": 0.45}, far_spacing=2.6, far_y=30.0, birch_max=999.0, far_sp="norway_spruce")
LOOK["birch"].update(
    # scratch test 1 (16 samples): leaves read as big bright yellow confetti, grass straw-yellow, moss lime: old brown
    # summer leaves, smaller and denser, greener grass, moss a little duller [p]
    leaf_mats=["birch_b", "birch_o", "birch_b", "birch_b", "birch_y"], leaf_scale=(0.5, 0.78), leaf_grid=0.1, leaf_p=0.7,
    grass_hex=("#6E8A3A", "#93A452"), moss_sat=1.0, moss_val=0.74)
LOOK["birch"].update(
    # round 2 (critics: quality 5, stand match 4): canopy and spruce in frame (fill birches past 12 m crown from
    # 2.2-4.5 m, fill spruces past 12 m dark tiered skirts from 0.3-1.2 m); far ground rises steeper past 30 m and the
    # trees go on to 105 m, so no horizon and no blue sky band; overcast bright world, thicker cool grey-green far haze
    # with a taller fog layer (the far slope is high); leaves 30 % smaller, mostly grey-brown / brown, clumped in
    # hollows and at stems; litter tint greyer (no red duff); more hummocks; lean 0-6 deg, stems 0.05-0.24 m; warmer
    # sun, green fill; stump grey-brown weathered wood; the game's sapling drawn as a young leafy birch [p all]
    r2b=True, birch_zb_far=(2.0, 3.8), birch_low_far=8.0, fill_w={"silver_birch": 1.0, "norway_spruce": 0.6},
    far_w={"silver_birch": 1.0, "norway_spruce": 0.8}, spruce_zb_far=(0.3, 1.2), low_far=12.0, slope_far=(30.0, 0.08), fill_ymax=105.0,
    world=("#C9D2CC", 1.0), fog=(0.0055, "#C4CFC8"), fog_far=0.045, fog_hs=22.0,
    leaf_mats=["birch_b", "birch_g", "birch_b", "birch_g", "birch_b", "birch_o", "birch_g", "birch_b", "birch_y", "birch_g"],
    leaf_scale=(0.35, 0.55), leaf_grid=0.08, leaf_p=0.85, leaf_clump=True,
    litter_tint="#C9B9A2", needle_warm=0.12, hum=0.24, broad=0.40, lean=(0.0, 6.0), fill_r=(0.05, 0.24),
    sun=((-0.75, -0.35, 0.50), 6.4, (1.0, 0.83, 0.60)), fill_col=(0.78, 0.92, 0.70), fill_k=0.5,
    birch_crown_hex=("#6E8A34", "#9CB44C"), birch_gaps=(0.56, 16.0), spruce_gaps=(0.52, 5.0), exposure=0.55, spruce_crown_hex=("#1C2C1A", "#2A3F26"), stump_grey=True, sap_leaf=True)
LOOK["birch"].update(
    # round 3 (critics: quality 5, stand match 5): the spruce wall read as camouflage -> far fill spruces are young
    # whole cones (2.6-5.5 m, tip in frame) with few crown holes and less contrast, the tall ones pushed into a far haze
    # from 12 m; aerial depth (far haze 0.045 -> 0.08, lighter cool grey); light +0.3 EV, stronger warm sun, less green
    # bounce, big (~8 m) gaps in the birch crowns so real sun patches land; the slope rises across the frame (left
    # higher) and more hummocks; wavy hair-grass tawny and taller over ~40 % of the floor, bilberry thinner; cones
    # smaller, darker, fewer away from spruce; no yellow leaf confetti, sizes 0.3-0.85, denser, sunk into the moss;
    # litter-patch edges feathered at 12 cm; grass kept off stumps; a leafier sapling; birch bark marks bolder, white
    # a little greyer [p all]
    r3b=True, spruce_young=(2.6, 5.5), spruce_young_p=0.65, spruce_young_d=30.0, spruce_gaps=(0.44, 24.0), spruce_crown_hex=("#22341E", "#314628"),
    fog=(0.0065, "#CDD6D2"), fog_far=0.08, far_r=(12.0, 50.0),
    exposure=0.85, sun=((-0.75, -0.35, 0.50), 7.2, (1.0, 0.84, 0.62)), fill_col=(0.86, 0.92, 0.84), fill_k=0.4,
    birch_big_gap=(0.12, 0.42), slope_x=(-0.18, 2.0, 10.0), hum=0.30, cush=0.10,
    grass_hex=("#6E843E", "#A48A68"), grass_cut=0.15, grass_grid=0.13, grass_scale=(0.7, 1.35), grass=1.0, shrub_cut=0.18,
    cone_k=0.7, cone_hex=("#4E3E30", "#66513E"), cone_base=0.01, cone_near=4.0,
    leaf_mats=["birch_g", "birch_b", "birch_g", "birch_b", "birch_o", "birch_g", "birch_b", "birch_g", "birch_b", "birch_g"],
    leaf_scale=(0.3, 0.85), leaf_grid=0.07, leaf_sink=0.001,
    duff_break=0.7, duff_break_s=0.12, stump_clear=True, sap_leaves=(24, 32), sap_leaf_s=(0.04, 0.065),
    birch_val=0.72, birch_tile=(0.55, 0.42))


def log(*a):
    fl.log(*a)


# ------------------------------------------------------------------ materials (crisp_forest_pano.py 391-620)
def moss_mat(name, lk):
    """crisp_forest_pano.moss_mat with the colours and velvet / sheen from LOOK, plus (ffs) a needle-tangle pattern in
    the litter: thin light needle lines over dark gaps (Voronoi edges, ~1.5 cm cells), so duff reads as needles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]

    def noise(scale, detail=2.0, rough=0.5):
        n = _n(nt, "ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        L.new(pos, n.inputs["Vector"])
        return n.outputs[0]
    mc = lk["moss"]
    big = noise(0.09)
    mid = noise(0.45, 3.0)
    kind = ramp01(nt, noise(1.1, 3.0, 0.55), 0.40, 0.60)
    col = mixc(nt, ramp01(nt, big, 0.38, 0.64), mc[0], mc[1])
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, mid, 0.5, 0.75), 0.45), col, mc[2])
    col = mixc(nt, _m(nt, "MULTIPLY", kind, 0.35), col, mc[3])
    relief = attr_node(nt, "relief")
    col = mixc(nt, ramp01(nt, relief, 0.45, 0.0), col, lk["hollow"])
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, relief, 0.5, 1.0), 0.6), col, lk["top"])
    vo = _n(nt, "ShaderNodeTexVoronoi", feature="SMOOTH_F1")
    vo.inputs["Scale"].default_value = 1 / 0.05
    vo.inputs["Randomness"].default_value = 1.0
    vo.inputs["Smoothness"].default_value = 0.6
    wn_ = _n(nt, "ShaderNodeTexNoise")
    wn_.inputs["Scale"].default_value = 9.0
    wn_.inputs["Detail"].default_value = 2.0
    L.new(pos, wn_.inputs["Vector"])
    warp = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    L.new(wn_.outputs["Color"], warp.inputs[0])
    warp.inputs[1].default_value = (0.05, 0.05, 0.05)
    L.new(pos, warp.inputs[2])
    L.new(warp.outputs[0], vo.inputs["Vector"])
    sep = _n(nt, "ShaderNodeSeparateColor")
    L.new(vo.outputs["Color"], sep.inputs[0])
    jit = _m(nt, "MULTIPLY_ADD", sep.outputs[0], 0.22, 0.88)
    jit = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", 1.0, jit), kind, jit)
    hsv = _n(nt, "ShaderNodeHueSaturation")
    L.new(col, hsv.inputs["Color"])
    L.new(jit, hsv.inputs["Value"])
    hsv.inputs["Hue"].default_value = 0.5
    col = hsv.outputs[0]
    lit = attr_node(nt, "litter")
    # ffs: needle tangle in the litter
    ve = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    ve.inputs["Scale"].default_value = 1 / 0.015
    L.new(warp.outputs[0], ve.inputs["Vector"])
    lines = ramp01(nt, ve.outputs["Distance"], 0.06, 0.0)
    duff = mixc(nt, ramp01(nt, mid, 0.3, 0.7), lk["duff"][0], lk["duff"][1])
    duff = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", 1.0, lines), 0.55), duff, "#3A271A")
    if lk.get("duff_break"):                                         # ffs r2: duff edges broken at ~3 cm, not decals
        lit = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", noise(1 / 0.03, 3.0, 0.65), 0.5), lk["duff_break"], lit)
    col = mixc(nt, ramp01(nt, lit, 0.40, 0.62), col, duff)
    ao = _n(nt, "ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.15
    col = mixc(nt, _m(nt, "MULTIPLY_ADD", ramp01(nt, ao.outputs["AO"], 0.2, 0.9), 0.55, 0.45), "#2F4416", col)
    con = attr_node(nt, "contact")                                  # ffs: darker soil ring at trunk feet
    col = mixc(nt, _m(nt, "MULTIPLY", con, 0.55), col, "#2A2116")
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    col = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "POWER", lw.outputs["Facing"], 2.0), lk["velvet"]), col, lk.get("velvet_col", "#E6EE9A"))
    L.new(col, bs.inputs["Base Color"])
    hA = _m(nt, "MULTIPLY_ADD", vo.outputs["Distance"], -1.0, _m(nt, "MULTIPLY", noise(1 / 0.006, 3.0, 0.6), 0.25))
    hB = _m(nt, "MULTIPLY", noise(1 / 0.007, 3.0, 0.6), 0.45)
    h = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", hB, hA), kind, hA)
    litk = ramp01(nt, lit, 0.35, 0.75)
    h = _m(nt, "MULTIPLY_ADD", h, _m(nt, "SUBTRACT", 1.0, litk), _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", lines, litk), 0.5))
    bp = _n(nt, "ShaderNodeBump")
    cdat = _n(nt, "ShaderNodeCameraData")
    L.new(_m(nt, "MULTIPLY", ramp01(nt, cdat.outputs["View Distance"], 22.0, 5.0), 0.55), bp.inputs["Strength"])
    bp.inputs["Distance"].default_value = 0.01
    L.new(h, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.8
    bs.inputs["Specular IOR Level"].default_value = 0.2
    bs.inputs["Sheen Weight"].default_value = lk["sheen"]
    bs.inputs["Sheen Roughness"].default_value = 0.35
    bs.inputs["Sheen Tint"].default_value = hexc("#EEF3A8")
    bs.inputs["Subsurface Weight"].default_value = 0.08
    bs.inputs["Subsurface Radius"].default_value = (0.5, 1.0, 0.25)
    bs.inputs["Subsurface Scale"].default_value = 0.01
    return m


def _bark_base(name, base, lichen, lichen_amt, mscale=(5.0, 5.0, 0.9)):
    """crisp_forest_pano.bark_mat (streaks + lichen blotches by tree id); returns the material and its nodes so the
    species can add plates / orange upper bark / birch marks on top."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    bs = principled(m)
    tc = _n(nt, "ShaderNodeTexCoord")
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = mscale
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    streak = _n(nt, "ShaderNodeTexNoise")
    streak.inputs["Scale"].default_value = 6.0
    streak.inputs["Detail"].default_value = 4.0
    L.new(mp.outputs[0], streak.inputs["Vector"])
    blot = _n(nt, "ShaderNodeTexNoise")
    blot.inputs["Scale"].default_value = 11.0
    blot.inputs["Detail"].default_value = 5.0
    blot.inputs["Roughness"].default_value = 0.62
    L.new(tc.outputs["Object"], blot.inputs["Vector"])
    tid = attr_node(nt, "tid")
    col = mixc(nt, ramp01(nt, streak.outputs[0], 0.35, 0.7), base[0], base[1])
    col = mixc(nt, _m(nt, "MULTIPLY", tid, 0.4), col, "#5C5A55")
    thr = _m(nt, "MULTIPLY_ADD", tid, 0.12, 0.58 - 0.1 * lichen_amt)
    lich = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    L.new(blot.outputs[0], lich.inputs["Value"])
    L.new(thr, lich.inputs["From Min"])
    L.new(_m(nt, "ADD", thr, 0.12), lich.inputs["From Max"])
    col = mixc(nt, lich.outputs["Result"], col, mixc(nt, ramp01(nt, streak.outputs[0], 0.3, 0.7), lichen[0], lichen[1]))
    h = _m(nt, "MULTIPLY_ADD", lich.outputs["Result"], 0.6, streak.outputs[0])
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Specular IOR Level"].default_value = 0.2
    return m, nt, bs, tc, col, h


def _finish(nt, bs, col, h, strength=0.7, dist=0.012):
    nt.links.new(col, bs.inputs["Base Color"])
    bp = _n(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])


def _vmap(nt, vec, scale_xyz):
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale_xyz
    nt.links.new(vec, mp.inputs["Vector"])
    return mp.outputs[0]


def _hsv(nt, col, val):
    hs = _n(nt, "ShaderNodeHueSaturation")
    nt.links.new(col, hs.inputs["Color"]) if not isinstance(col, str) else setattr(hs.inputs["Color"], "default_value", hexc(col))
    hs.inputs["Value"].default_value = val
    return hs.outputs[0]


def _vor_edge(nt, vec, scale_xyz, cell, warp=0.6, gvar=1.4):
    """Voronoi cell edges on a noise-warped vector (warp in cells), so the plates are ragged, not polygons [p]."""
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale_xyz
    nt.links.new(vec, mp.inputs["Vector"])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 0.6 / cell
    wn.inputs["Detail"].default_value = 4.0
    wn.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs[0], wn.inputs["Vector"])
    wv = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(wn.outputs["Color"], wv.inputs[0])
    wv.inputs[1].default_value = (warp * cell,) * 3
    nt.links.new(mp.outputs[0], wv.inputs[2])
    v = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    v.inputs["Scale"].default_value = 1 / cell
    v.inputs["Randomness"].default_value = 1.0
    nt.links.new(wv.outputs[0], v.inputs["Vector"])
    gw = _n(nt, "ShaderNodeTexNoise")               # groove width varies along the groove
    gw.inputs["Scale"].default_value = 0.3 / cell
    nt.links.new(mp.outputs[0], gw.inputs["Vector"])
    return _m(nt, "DIVIDE", v.outputs["Distance"], _m(nt, "MULTIPLY_ADD", gw.outputs[0], gvar, 0.3 - 0.1 * (gvar - 1.4)))


def pine_bark(name="pine_bark"):
    """Scots pine (species.py tell: orange-red flaking bark above, thick grey-brown plates below): the pano bark, then
    deep plate grooves fading out upward and the orange upper bark from the species' `upper` share (attribute hz =
    height / tree height), with paler flakes in it [p]."""
    b = SPECIES["scots_pine"]["bark"]
    m, nt, bs, tc, col, h = _bark_base(name, b["base"], b["lichen"], b["lichen_amt"])
    hz = attr_node(nt, "hz")
    grooves = ramp01(nt, _vor_edge(nt, tc.outputs["Object"], (1.0, 1.0, 0.22), 0.09, 0.8, 2.2), 0.0, 0.06)  # 1 on plates
    tone = fl.noise_tex(nt, _vmap(nt, tc.outputs["Object"], (1.0, 1.0, 0.22)), 1 / 0.09, 1.0)       # r2: per-plate tone
    col = mixc(nt, ramp01(nt, tone, 0.3, 0.7), _hsv(nt, col, 0.82), _hsv(nt, col, 1.15))
    low = ramp01(nt, hz, b["upper"][1] - 0.05, b["upper"][1] - 0.3)                                  # 1 low down
    col = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", 1.0, grooves), _m(nt, "MULTIPLY_ADD", low, 0.75, 0.15)), col, "#2C241F")
    fl_ = ramp01(nt, fl.noise_tex(nt, tc.outputs["Object"], 18.0, 3.0, 0.6), 0.45, 0.7)
    orange = mixc(nt, fl_, b["upper"][0], "#D69058")
    up = ramp01(nt, _m(nt, "MULTIPLY_ADD", fl.noise_tex(nt, tc.outputs["Object"], 2.0), 0.12, hz), b["upper"][1] - 0.12, b["upper"][1] + 0.04)
    col = mixc(nt, up, col, orange)
    h = _m(nt, "MULTIPLY_ADD", grooves, _m(nt, "MULTIPLY_ADD", low, 0.9, 0.15), _m(nt, "MULTIPLY", h, 0.3))
    _finish(nt, bs, col, h, 1.0, 0.035)
    return m


def birch_bark(name="birch_bark"):
    """Silver birch (tell: white bark, black and rugged at the base with dark diamond fissures): the pano bark in
    white (dimmed so the sun does not blow it out), dark horizontal lenticel dashes, and a per-tree dark rugged base
    (0.3-1.5 m by tree id, ragged top edge) with pale ridges between deep fissures [p]."""
    b = SPECIES["silver_birch"]["bark"]
    base = tuple(ck.mixhex(c, "#8C8A84", 0.3 if _LK.get("r5") else 0.12) for c in b["base"])   # r5: below the lichen, no glow [p]
    m, nt, bs, tc, col, h = _bark_base(name, base, b["lichen"], b["lichen_amt"])
    pos = tc.outputs["Object"]
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (22.0, 22.0, 150.0)
    nt.links.new(pos, mp.inputs["Vector"])
    ln = _n(nt, "ShaderNodeTexNoise")
    ln.inputs["Scale"].default_value = 1.0
    ln.inputs["Detail"].default_value = 1.0
    nt.links.new(mp.outputs[0], ln.inputs["Vector"])
    dash = ramp01(nt, ln.outputs[0], 0.64, 0.72)
    col = mixc(nt, _m(nt, "MULTIPLY", dash, 0.85), col, b["lenticels"])
    zl, tid = attr_node(nt, "zl"), attr_node(nt, "tid")
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 2.5, 3.0), 0.5), 0.6, _m(nt, "MULTIPLY_ADD", tid, 1.2, 0.3))
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 9.0, 3.0), 0.5), 0.35, edge)   # r2: ragged
    dark = ramp01(nt, _m(nt, "SUBTRACT", zl, edge), 0.75, -0.45)     # r4: blends up unevenly over ~1.2 m [p]
    mpb = _n(nt, "ShaderNodeMapping")                                  # r4: dark horizontal bands 2-10 cm tall [p]
    mpb.inputs["Scale"].default_value = (2.5, 2.5, 22.0)
    nt.links.new(pos, mpb.inputs["Vector"])
    band = ramp01(nt, fl.noise_tex(nt, mpb.outputs[0], 1.0, 3.0, 0.55), 0.66, 0.74)
    col = mixc(nt, _m(nt, "MULTIPLY", band, 0.8), col, "#3C3631")
    patch = _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, _vmap(nt, pos, (1.0, 1.0, 2.5)), 7.0, 3.0), 0.64, 0.7),
               ramp01(nt, zl, 3.2, 1.0))                                    # r2: black fissure patches up to ~3 m
    dark = _m(nt, "MAXIMUM", dark, patch)
    ridge = ramp01(nt, _vor_edge(nt, pos, (1.0, 1.0, 0.3), 0.05), 0.0, 0.04)
    rugged = mixc(nt, ridge, "#1E1A17", "#56504A")
    col = mixc(nt, dark, col, rugged)
    h = _m(nt, "MULTIPLY_ADD", dark, _m(nt, "MULTIPLY", ridge, 1.2), _m(nt, "MULTIPLY", h, 0.25))
    _finish(nt, bs, col, h, 0.8, 0.015)
    return m


def log_mat(name="log_bark", tex=None):
    """A fallen pine, round 2 (critic: the Voronoi net read as cracked mud, wood patches as stickers, moss as pebbles):
    bark plates stretched along the log (attributes sl = metres along, ul = metres around) with per-plate tone and wide,
    varied grooves; rarer peeled decayed wood (#8A5A3A, critic hex) with a grain along the log; moss as a continuous
    strip on the top with a ragged edge and a fine strand texture [p]."""
    m, nt, bs, tc, col, h = _bark_base(name, ("#5A5248", "#746A5E"), ("#8E957E", "#A9AE98"), 0.5)
    L = nt.links
    pos = tc.outputs["Object"]
    cx = _n(nt, "ShaderNodeCombineXYZ")
    L.new(attr_node(nt, "ul"), cx.inputs["X"])
    L.new(attr_node(nt, "sl"), cx.inputs["Z"])
    vec = cx.outputs[0]
    if tex:   # r3: the plated pine bark photo laid along the log (around = ul, along = sl), no Voronoi [p]
        cv = _n(nt, "ShaderNodeCombineXYZ")
        L.new(attr_node(nt, "ul"), cv.inputs["X"])
        L.new(attr_node(nt, "sl"), cv.inputs["Y"])
        pv = _map(nt, cv.outputs[0], (1 / 0.26, 1 / 2.1, 1))
        pc = _img(nt, os.path.join(tex, "bark_col.png"), pv).outputs["Color"]
        grooves = ramp01(nt, _img(nt, os.path.join(tex, "bark_h.png"), pv, data=True).outputs["Color"], 0.35, 0.6)
        col = _hsv(nt, _blend(nt, "MULTIPLY", 0.6, pc, "#D0B090"), _LK.get("log_val", 1.15))
    else:
        grooves = ramp01(nt, _vor_edge(nt, vec, (1.0, 1.0, 0.25), 0.07, 0.8, 2.4), 0.0, 0.07)       # 1 on plates
        tone = fl.noise_tex(nt, _vmap(nt, vec, (1.0, 1.0, 0.25)), 1 / 0.07, 1.0)
        col = mixc(nt, ramp01(nt, tone, 0.3, 0.7), _hsv(nt, col, 0.78), _hsv(nt, col, 1.12))
        col = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", 1.0, grooves), 0.8), col, "#231D18")
    wood = ramp01(nt, attr_node(nt, "wood"), 0.3, 0.6)
    grain = fl.noise_tex(nt, _vmap(nt, vec, (30.0, 30.0, 0.8)), 1.0, 4.0, 0.6)
    wc = mixc(nt, ramp01(nt, grain, 0.3, 0.7), "#6E4630", "#8A5A3A")
    wc = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, pos, 6.0, 3.0), 0.5, 0.8), 0.6), wc, "#7A6A58")
    col = mixc(nt, wood, col, wc)
    mo = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 1 / 0.025, 3.0, 0.65), 0.5), 0.55, attr_node(nt, "mossy"))
    if _LK.get("r5"):   # r5 (critics: a smooth band, clean edges): edge broken at 8 cm too, moss spills into the cracks [p]
        mo = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 1 / 0.08, 3.0, 0.6), 0.5), 0.5, mo)
        mossy = _m(nt, "MAXIMUM", ramp01(nt, mo, 0.44, 0.5), _m(nt, "MULTIPLY", ramp01(nt, mo, 0.2, 0.4), _m(nt, "SUBTRACT", 1.0, grooves)))
    else:
        mossy = ramp01(nt, mo, 0.42, 0.52)
    strand = fl.noise_tex(nt, pos, 1 / 0.004, 3.0, 0.7)
    mc = mixc(nt, ramp01(nt, fl.noise_tex(nt, pos, 9.0, 3.0), 0.35, 0.65), "#46562A", "#6A7A38")
    if _LK.get("r5"):   # cushions: darker gaps every ~3 cm, so it reads as clumps, not felt
        cush = fl.noise_tex(nt, pos, 1 / 0.03, 3.0, 0.6)
        mc = mixc(nt, ramp01(nt, cush, 0.3, 0.6), _hsv(nt, mc, 0.45), mc)
        strand = _m(nt, "MULTIPLY_ADD", cush, 0.8, strand)
    mc = mixc(nt, ramp01(nt, strand, 0.35, 0.7), _hsv(nt, mc, 0.6), _hsv(nt, mc, 1.2))
    col = mixc(nt, mossy, col, mc)
    h = _m(nt, "MULTIPLY_ADD", grooves, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", 1.0, wood), _m(nt, "SUBTRACT", 1.0, mossy)),
           _m(nt, "MULTIPLY_ADD", grain, _m(nt, "MULTIPLY", wood, 0.3), _m(nt, "MULTIPLY", strand, _m(nt, "MULTIPLY", mossy, 0.6))))
    _finish(nt, bs, col, h, 1.0, 0.02)
    return m


def endgrain_mat(name="log_end"):
    """Broken / cut log ends (critic: a flat brown disc): growth rings from attribute er (metres from the pith), radial
    checking cracks from the angle (ca, sa), greyer weathered rim [p]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    er = attr_node(nt, "er")
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    wob = _m(nt, "MULTIPLY_ADD", fl.noise_tex(nt, pos, 30.0, 2.0), 0.004, er)
    rings = _m(nt, "SINE", _m(nt, "MULTIPLY", wob, 2 * math.pi / 0.0045))
    col = mixc(nt, ramp01(nt, rings, -0.3, 0.6), "#4A3020", "#6A4C32")     # r4: darker, it sat on top of the scene [p]
    if _LK.get("r5"):   # r5 (critic: an obvious ring disc; fine rings alias to hatching): faint rings, darker rim [p]
        col = mixc(nt, ramp01(nt, rings, -0.3, 0.6), "#40301F", "#4C3826")
    col = mixc(nt, ramp01(nt, er, 0.15, 0.30), col, "#3E3A34" if _LK.get("r5") else "#4E4840")
    cxy = _n(nt, "ShaderNodeCombineXYZ")
    nt.links.new(_m(nt, "MULTIPLY", attr_node(nt, "ca"), 2.5), cxy.inputs["X"])
    nt.links.new(_m(nt, "MULTIPLY", attr_node(nt, "sa"), 2.5), cxy.inputs["Y"])
    cr = fl.noise_tex(nt, cxy.outputs[0], 1.6, 2.0)
    crack = _m(nt, "MULTIPLY", ramp01(nt, _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", cr, 0.5)), 0.018, 0.0), ramp01(nt, er, 0.02, 0.06))
    col = mixc(nt, crack, col, "#1E1610")
    nt.links.new(col, bs.inputs["Base Color"])
    bp = _n(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(_m(nt, "SUBTRACT", _m(nt, "MULTIPLY", rings, 0.2), crack), bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.9
    return m


def crown_gaps(m, hole, scale=1.1, big=None):
    """crisp_forest_pano.crown_gaps: dithered holes with transparent shadows, so the sun comes through dappled."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    surf = out.inputs["Surface"].links[0].from_socket
    nz = _n(nt, "ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(_n(nt, "ShaderNodeTexCoord").outputs["Object"], nz.inputs["Vector"])
    fac = ramp01(nt, nz.outputs[0], hole - 0.02, hole + 0.02)
    if big:   # birch r3: large (~8 m) open gaps so whole sun patches reach the floor [p]
        nb = _n(nt, "ShaderNodeTexNoise")
        nb.inputs["Scale"].default_value = big[0]
        nb.inputs["Detail"].default_value = 2.0
        nt.links.new(_n(nt, "ShaderNodeTexCoord").outputs["Object"], nb.inputs["Vector"])
        fac = _m(nt, "MULTIPLY", fac, ramp01(nt, nb.outputs[0], big[1] - 0.03, big[1] + 0.03))
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    mx = _n(nt, "ShaderNodeMixShader")
    nt.links.new(fac, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(surf, mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    for k, v in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
        try:
            setattr(m, k, v)
        except Exception as e:  # noqa: BLE001
            log("WARN crown", k, e)


# ------------------------------------------------------------------ r3: photo materials (use:texture photos only)
# pine_ridge round 3 (Luke / orchestrator: no procedural cell / Voronoi pattern on the ground, real furrowed pine bark,
# real crowns, not clay). Textures from look/rounds/r3_gate/make_tex.py: Luke's own luke_1030_* (moss, litter, wood
# sorrel) and the CC0 pine_ridge photos floor_45_03 (needle litter, plated pine bark) and eye_level_05 (pine crowns).
# Tile sizes, mixes and tints are drawing choices [p all].
def _photo_dir(lk):
    d = os.environ.get("FFS_PHOTO_TEX") or os.path.join(fc.STANDS, lk["photo"])
    if not os.path.isdir(d):
        raise SystemExit("STOP photo textures missing: %s (run make_tex.py)" % d)
    return d


def _img(nt, path, vec, data=False, proj="FLAT", blend=0.0):
    im = _n(nt, "ShaderNodeTexImage")
    im.image = bpy.data.images.load(path, check_existing=True)
    if data:
        im.image.colorspace_settings.name = "Non-Color"
    im.projection, im.projection_blend, im.extension = proj, blend, "REPEAT"
    im.interpolation = "Cubic" if not data else "Linear"
    nt.links.new(vec, im.inputs["Vector"])
    return im


def _map(nt, vec, scale, rot=0.0, loc=(0.0, 0.0, 0.0)):
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot))
    mp.inputs["Location"].default_value = loc
    nt.links.new(vec, mp.inputs["Vector"])
    return mp.outputs[0]


def _photo2(nt, d, key, pos, sx, sy, brk):
    """one photo texture sampled twice (second copy rotated 37 deg, 0.77x size, offset) and blended by a 1-3 m noise,
    so the tile repeat does not show [p]"""
    c1 = _img(nt, os.path.join(d, key + "_col.png"), _map(nt, pos, (1 / sx, 1 / sy, 1)))
    h1 = _img(nt, os.path.join(d, key + "_h.png"), _map(nt, pos, (1 / sx, 1 / sy, 1)), data=True)
    v2 = _map(nt, pos, (1 / (0.77 * sx), 1 / (0.77 * sy), 1), 37.0, (0.37, 0.61, 0.0))
    c2 = _img(nt, os.path.join(d, key + "_col.png"), v2)
    h2 = _img(nt, os.path.join(d, key + "_h.png"), v2, data=True)
    return mixc(nt, brk, c1.outputs["Color"], c2.outputs["Color"]), mixc(nt, brk, h1.outputs["Color"], h2.outputs["Color"])


def _blend(nt, kind, fac, a, b):
    mx = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=kind, clamp_factor=True)
    nt.links.new(fac, mx.inputs[0]) if not isinstance(fac, (int, float)) else setattr(mx.inputs[0], "default_value", fac)
    for i, c in ((6, a), (7, b)):
        nt.links.new(c, mx.inputs[i]) if not isinstance(c, str) else setattr(mx.inputs[i], "default_value", hexc(c))
    return mx.outputs[2]


def photo_ground_mat(name, lk, hollow_k=0.45, litter=True, tile=1.0):
    """The floor from photos: Luke's moss carpets (2), his mixed moss / needle / twig litter and his wood-sorrel patch,
    the CC0 needle litter where the `litter` attribute says duff. No Voronoi, no cells: every small-scale pattern is a
    photo; noise only decides which photo shows where (patches 0.5-10 m) [p]."""
    d = _photo_dir(lk)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]

    def noise(scale, detail=2.0, rough=0.5):
        return fl.noise_tex(nt, pos, scale, detail, rough)
    brk = ramp01(nt, noise(0.45, 3.0), 0.42, 0.58)
    moss_c, moss_h = _photo2(nt, d, "moss", pos, 1.3 * tile, 1.3 * tile, brk)
    moss2_c, moss2_h = _photo2(nt, d, "moss2", pos, 1.1 * tile, 1.1 * tile, brk)
    mix_c, mix_h = _photo2(nt, d, "mixed", pos, 1.25 * tile, 1.25 * tile, brk)
    sor_c, sor_h = _photo2(nt, d, "sorrel", pos, 1.0 * tile, 1.0 * tile, brk)
    f1 = ramp01(nt, noise(0.11, 2.0), 0.40, 0.62)
    f2 = _m(nt, "MULTIPLY", ramp01(nt, noise(0.33, 3.0), 0.50, 0.70), lk.get("photo_mixed", 0.8))
    f3 = _m(nt, "MULTIPLY", ramp01(nt, noise(0.6, 3.0), 0.60, 0.74), lk.get("photo_sorrel", 0.5))
    col, h = mixc(nt, f1, moss_c, moss2_c), mixc(nt, f1, moss_h, moss2_h)
    col, h = mixc(nt, f2, col, mix_c), mixc(nt, f2, h, mix_h)
    col, h = mixc(nt, f3, col, sor_c), mixc(nt, f3, h, sor_h)
    hm = _n(nt, "ShaderNodeHueSaturation")          # Luke's moss photos are overcast-pale: a little more green, darker [p]
    L.new(col, hm.inputs["Color"])
    hm.inputs["Saturation"].default_value = lk.get("moss_sat", 1.3)
    hm.inputs["Value"].default_value = lk.get("moss_val", 0.8)
    col = hm.outputs[0]
    relief = attr_node(nt, "relief")
    if hollow_k:
        col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, relief, 0.45, 0.0), hollow_k), col, _hsv(nt, col, 0.62))
    if litter:
        lt = lk.get("litter_tile", (1.0, 0.375))
        nd_c, nd_h = _photo2(nt, d, lk.get("litter_key", "needles"), pos, lt[0], lt[1], brk)
        lit = attr_node(nt, "litter")
        if lk.get("duff_break"):
            lit = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", noise(1 / lk.get("duff_break_s", 0.05), 3.0, 0.65), 0.5), lk["duff_break"], lit)
        nd_c = _hsv(nt, _blend(nt, "MULTIPLY", lk.get("needle_warm", 0.6), nd_c, lk.get("litter_tint", "#F0B482")), 0.9)   # grey overcast photo -> orange-brown duff
        lf = ramp01(nt, lit, 0.40, 0.62)
        col, h = mixc(nt, lf, col, nd_c), mixc(nt, lf, h, nd_h)
    if lk.get("lichen"):        # r4: pale Cladonia patches (eye_level_05) where the floor is high and open [p]
        lic = _m(nt, "MULTIPLY", ramp01(nt, noise(0.5, 3.0), 0.62, 0.68), ramp01(nt, relief, 0.25, 0.6))
        lic = _m(nt, "MULTIPLY", lic, ramp01(nt, noise(1 / 0.08, 3.0, 0.6), 0.35, 0.55))
        lcol = mixc(nt, ramp01(nt, noise(1 / 0.02, 3.0, 0.6), 0.3, 0.7), "#9EA48E", "#C9CBB8")
        col = mixc(nt, _m(nt, "MULTIPLY", lic, 0.9), col, lcol)
    hs = _n(nt, "ShaderNodeHueSaturation")
    L.new(col, hs.inputs["Color"])
    hs.inputs["Saturation"].default_value = lk.get("photo_sat", 0.88)
    hs.inputs["Value"].default_value = lk.get("photo_val", 1.0)
    col = hs.outputs[0]
    ao = _n(nt, "ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.15
    col = _blend(nt, "MULTIPLY", _m(nt, "MULTIPLY", ramp01(nt, ao.outputs["AO"], 0.9, 0.2), 0.5), col, "#5A6048")
    con = attr_node(nt, "contact")
    col = mixc(nt, _m(nt, "MULTIPLY", con, 0.55), col, "#2A2116")
    L.new(col, bs.inputs["Base Color"])
    bp = _n(nt, "ShaderNodeBump")
    cdat = _n(nt, "ShaderNodeCameraData")
    L.new(_m(nt, "MULTIPLY", ramp01(nt, cdat.outputs["View Distance"], 24.0, 4.0), 0.8), bp.inputs["Strength"])
    bp.inputs["Distance"].default_value = 0.012
    L.new(h, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Specular IOR Level"].default_value = 0.2
    bs.inputs["Sheen Weight"].default_value = 0.0      # sheen at the grazing hunt angle washed the moss grey-white
    bs.inputs["Subsurface Weight"].default_value = 0.05
    bs.inputs["Subsurface Radius"].default_value = (0.5, 1.0, 0.25)
    bs.inputs["Subsurface Scale"].default_value = 0.01
    return m


def pine_bark_photo(lk, name="pine_bark"):
    """Scots pine bark from the CC0 photo floor_45_03 (deep grey-brown plates and furrows, box-projected, vertical),
    warmed toward grey-brown low down; above the species' `upper` share the same photo at half size tinted to the
    orange-red upper bark with paler flakes (species.py tell: orange-red flaking bark above, thick grey-brown plates
    below) [p]."""
    d = _photo_dir(lk)
    b = SPECIES["scots_pine"]["bark"]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid = attr_node(nt, "tid")
    hz = attr_node(nt, "hz")
    off = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(tid, off.inputs[0])
    off.inputs[1].default_value = (3.1, 7.3, 11.7)
    nt.links.new(pos, off.inputs[2])
    vlo = _map(nt, off.outputs[0], (1 / 0.26, 1 / 0.26, 1 / 2.1))
    vup = _map(nt, off.outputs[0], (1 / 0.13, 1 / 0.13, 1 / 0.9))
    cl = _img(nt, os.path.join(d, "bark_col.png"), vlo, proj="BOX", blend=0.3).outputs["Color"]
    hl = _img(nt, os.path.join(d, "bark_h.png"), vlo, data=True, proj="BOX", blend=0.3).outputs["Color"]
    cu = _img(nt, os.path.join(d, "bark_col.png"), vup, proj="BOX", blend=0.3).outputs["Color"]
    hu = _img(nt, os.path.join(d, "bark_h.png"), vup, data=True, proj="BOX", blend=0.3).outputs["Color"]
    low = _blend(nt, "MULTIPLY", lk.get("bark_warm", 0.55), cl, "#D8B494")          # grey-green photo -> grey-brown
    low = _hsv(nt, low, lk.get("bark_val", 1.6))
    low = mixc(nt, _m(nt, "MULTIPLY", tid, 0.5), _hsv(nt, low, 0.85), _hsv(nt, low, 1.12))
    gray = _n(nt, "ShaderNodeRGBToBW")
    nt.links.new(cu, gray.inputs[0])
    om = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", clamp_factor=True)
    om.inputs[0].default_value = 1.0
    om.inputs[6].default_value = hexc(b["upper"][0])
    cmb = _n(nt, "ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(_m(nt, "MULTIPLY", gray.outputs[0], 11.0), cmb.inputs[k])       # photo mean ~0.07 linear -> ~0.8
    nt.links.new(cmb.outputs[0], om.inputs[7])
    orange = om.outputs[2]
    flk = ramp01(nt, fl.noise_tex(nt, vup, 3.0, 3.0, 0.6), 0.55, 0.75)
    orange = mixc(nt, _m(nt, "MULTIPLY", flk, 0.5), orange, "#D69058")
    if lk.get("r5"):   # r5 (critics: a hard flat band): tall flame-shaped noise tongues, per tree 2-10 m [p]
        zl = attr_node(nt, "zl")
        tongue = _m(nt, "SUBTRACT", fl.noise_tex(nt, _vmap(nt, pos, (2.6, 2.6, 0.32)), 1.0, 3.0, 0.55), 0.5)
        zc = _m(nt, "SUBTRACT", _m(nt, "MULTIPLY_ADD", tongue, 4.5, _m(nt, "MULTIPLY_ADD", fl.noise_tex(nt, pos, 1.5, 3.0), 1.0, zl)),
                _m(nt, "MULTIPLY_ADD", tid, 6.0, 3.5))
        up = ramp01(nt, zc, -0.25, 0.25)
        low = _blend(nt, "MIX", 0.38, low, "#4A3F3D")                                   # near-black purple-grey plates
        orange = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, vup, 1.2, 3.0), 0.35, 0.7), 0.45), orange, "#B8643A")
        orange = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, hu, 0.42, 0.18), 0.75), orange, "#4A2A1C")   # dark flake cracks
    elif lk.get("r4"):   # r4 (critic): the change at a fixed 3-5 m per tree (tid), over ~1 m, not by height share [p]
        zl = attr_node(nt, "zl")
        zc = _m(nt, "SUBTRACT", _m(nt, "MULTIPLY_ADD", fl.noise_tex(nt, pos, 1.5, 3.0), 1.2, zl), _m(nt, "MULTIPLY_ADD", tid, 2.0, 3.6))
        up = ramp01(nt, zc, -0.5, 0.5)
        low = _blend(nt, "MIX", 0.25, low, "#5F5041")
    else:
        up = ramp01(nt, _m(nt, "MULTIPLY_ADD", fl.noise_tex(nt, pos, 2.0), 0.12, hz), b["upper"][1] - 0.12, b["upper"][1] + 0.04)
    col = mixc(nt, up, low, orange)
    h = mixc(nt, up, hl, hu)
    _finish(nt, bs, col, h, 1.0, 0.03)
    bs.inputs["Roughness"].default_value = 0.88
    bs.inputs["Specular IOR Level"].default_value = 0.2
    return m


def spruce_bark(name="spruce_bark"):
    """Norway spruce (tell: orange-brown finely flaking bark, later grey-brown and scaly): the pano bark_mat (same
    base hexes as species.py) plus fine scale flakes [p]."""
    b = SPECIES["norway_spruce"]["bark"]
    m, nt, bs, tc, col, h = _bark_base(name, b["base"], b["lichen"], b["lichen_amt"])
    pos = tc.outputs["Object"]
    sc_ = fl.noise_tex(nt, _vmap(nt, pos, (1.0, 1.0, 0.6)), 1 / 0.025, 3.0, 0.6)
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, sc_, 0.55, 0.75), 0.5), col, "#6E5A48")
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, sc_, 0.35, 0.2), 0.6), col, "#3A342E")
    h = _m(nt, "MULTIPLY_ADD", sc_, 0.6, _m(nt, "MULTIPLY", h, 0.4))
    _finish(nt, bs, col, h, 0.8, 0.01)
    return m


def birch_bark_photo(lk, name="birch_bark"):
    """Silver birch (tell: white bark, black and rugged at the base with dark diamond fissures) from the CC0 photo
    birch_slope/ground_closeup_02: its white bark with dark lenticel dashes box-projected (photo horizontal = around
    the trunk), and its dark rugged edge as the per-tree base (0.3-1.5 m by tree id, ragged top) plus dark fissure
    patches up to ~3 m, as birch_bark() places them [p]."""
    d = _photo_dir(lk)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid, zl = attr_node(nt, "tid"), attr_node(nt, "zl")
    off = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(tid, off.inputs[0])
    off.inputs[1].default_value = (3.1, 7.3, 11.7)
    nt.links.new(pos, off.inputs[2])
    bt = lk.get("birch_tile", (0.34, 0.26))   # birch r3: bolder lenticel bands (bigger tile) [p]
    vw = _map(nt, off.outputs[0], (1 / bt[0], 1 / bt[0], 1 / bt[1]))
    vd = _map(nt, off.outputs[0], (1 / 0.22, 1 / 0.22, 1 / 0.9))
    wc = _img(nt, os.path.join(d, "birch_col.png"), vw, proj="BOX", blend=0.3).outputs["Color"]
    wh = _img(nt, os.path.join(d, "birch_h.png"), vw, data=True, proj="BOX", blend=0.3).outputs["Color"]
    dc = _img(nt, os.path.join(d, "birchdark_col.png"), vd, proj="BOX", blend=0.3).outputs["Color"]
    dh = _img(nt, os.path.join(d, "birchdark_h.png"), vd, data=True, proj="BOX", blend=0.3).outputs["Color"]
    white = _hsv(nt, wc, lk.get("birch_val", 0.8))
    white = mixc(nt, _m(nt, "MULTIPLY", tid, 0.35), white, _hsv(nt, white, 0.85))
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 2.5, 3.0), 0.5), 0.6, _m(nt, "MULTIPLY_ADD", tid, 1.2, 0.3))
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 9.0, 3.0), 0.5), 0.35, edge)
    dark = ramp01(nt, _m(nt, "SUBTRACT", zl, edge), 0.75, -0.45)
    patch = _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, _vmap(nt, pos, (1.0, 1.0, 2.5)), 7.0, 3.0), 0.64, 0.7),
               ramp01(nt, zl, 3.2, 1.0))
    dark = _m(nt, "MAXIMUM", dark, patch)
    col = mixc(nt, dark, white, _hsv(nt, dc, 0.85))
    h = mixc(nt, dark, wh, dh)
    _finish(nt, bs, col, h, 0.9, 0.012)
    bs.inputs["Roughness"].default_value = 0.7
    bs.inputs["Specular IOR Level"].default_value = 0.25
    return m


def crown_photo(lk, name="crown_pine"):
    """Pine crowns textured with the CC0 photo eye_level_05's crowns keyed off the sky: the photo's needle clumps and
    limbs show, its sky gaps are holes (dithered, with transparent shadows, so the sun dapples through), on the pano
    lathe crowns [p]."""
    d = _photo_dir(lk)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    v = _map(nt, pos, (1 / 7.0, 1 / 7.0, 1 / 1.5))
    im = _img(nt, os.path.join(d, "crown_rgba.png"), v, proj="BOX", blend=0.35)
    im.image.alpha_mode = "STRAIGHT"
    col = _hsv(nt, im.outputs["Color"], lk.get("crown_val", 0.95))
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.7
    bs.inputs["Subsurface Weight"].default_value = 0.12
    bs.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.3)
    bs.inputs["Subsurface Scale"].default_value = 0.02
    gap = ramp01(nt, fl.noise_tex(nt, pos, 0.9, 3.0), 0.53, 0.57)       # big sky holes, so the sun dapples the floor [p]
    al = _m(nt, "MULTIPLY", ramp01(nt, im.outputs["Alpha"], 0.35, 0.8), _m(nt, "SUBTRACT", 1.0, gap))
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    mx = _n(nt, "ShaderNodeMixShader")
    nt.links.new(al, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    for k, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
        try:
            setattr(m, k, val)
        except Exception as e:  # noqa: BLE001
            log("WARN crown", k, e)
    return m


def crown_needles(lk, name="crown_pine"):
    """r5 (critics: the photo-alpha crowns read as grey wireframe lattice balls): solid deep green-black needle tufts.
    Alpha = ~45 cm needle clumps with ragged ~6 cm tuft edges, cut by big sky gaps (dithered, transparent shadows so
    the sun dapples the floor); a little translucency; fine needle bump [p]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    clump = fl.noise_tex(nt, pos, 1 / 0.45, 3.0, 0.55)
    fine = fl.noise_tex(nt, pos, 1 / 0.06, 2.0, 0.6)
    solid = ramp01(nt, _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fine, 0.5), 0.4, clump), 0.40, 0.45)
    gap = ramp01(nt, fl.noise_tex(nt, pos, 0.9, 3.0), 0.56, 0.60)
    al = _m(nt, "MULTIPLY", solid, _m(nt, "SUBTRACT", 1.0, gap))
    col = mixc(nt, ramp01(nt, fl.noise_tex(nt, pos, 1 / 0.8, 2.0), 0.3, 0.7), "#2A3820", "#43542F")
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, fine, 0.55, 0.8), 0.5), col, "#56663A")    # lit needle tips
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.65
    bs.inputs["Subsurface Weight"].default_value = 0.15
    bs.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.3)
    bs.inputs["Subsurface Scale"].default_value = 0.02
    bp = _n(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(fine, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    mx = _n(nt, "ShaderNodeMixShader")
    nt.links.new(al, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(bs.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    for k, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
        try:
            setattr(m, k, val)
        except Exception as e:  # noqa: BLE001
            log("WARN crown", k, e)
    return m


def materials(lk):
    photo = bool(lk.get("photo"))
    r4 = bool(lk.get("r4"))
    T = dict(
        moss=photo_ground_mat("ground_moss", lk) if photo else moss_mat("ground_moss", lk),
        log_moss=photo_ground_mat("log_moss", dict(lk, lichen=0, moss_sat=1.0, moss_val=0.7) if r4 else lk, hollow_k=0.0, litter=False, tile=lk.get("log_moss_tile", 1.0)) if photo else
        moss_mat("log_moss", dict(lk, moss=("#4E6428", "#6E8236", "#7A8A3E", "#76783A"), top="#8A9A48", velvet=0.1, sheen=0.3)),
        pine_bark=pine_bark_photo(lk) if photo else pine_bark(),
        birch_bark=birch_bark_photo(lk) if lk.get("birch_photo") else birch_bark(),
        spruce_bark=spruce_bark(), crown_spruce=ck.clay("crown_spruce", *lk.get("spruce_crown_hex", ("#2B4429", "#3E5F36")), rough=0.75, dent=0.35, depth=0.03, sss=0.05),
        log=log_mat(tex=_photo_dir(lk) if photo else None), log_end=endgrain_mat(),
        twig=ck.clay("twig", "#7A7066", "#968B7E", rough=0.85, dent=0.02, depth=0.0006),
        crown_pine=crown_photo(lk) if photo and not lk.get("r5") else ck.clay("crown_pine", "#34502A", "#55733A", rough=0.75, dent=0.35, depth=0.03, sss=0.05),
        crown_birch=ck.clay("crown_birch", *(lk["birch_crown_hex"] if lk.get("birch_crown_hex") else ("#3E5A26", "#5A7232") if r4 else (SPECIES["silver_birch"]["crown"]["hexes"][1], SPECIES["silver_birch"]["crown"]["hexes"][0])),
                            rough=0.6, dent=0.05 if r4 else 0.2, depth=0.02, sss=0.25 if lk.get("r2b") else 0.12),
        sapling=ck.clay("sapling", "#3E5A2E", "#58763C", rough=0.7, dent=0.05, depth=0.004, sss=0.05),
        stem_g=ck.clay("stem_g", *(("#4E6A2C", "#5E7A34") if r4 else ("#5F7D33", "#7C8F3B")), rough=0.7, dent=0.01, depth=0.0004),
        # r4 (critic): bilberry darker and bluer, about sRGB 70,105,45, not lime [p]
        leaf_a=ck.clay("leaf_a", *(("#3E5E28", "#4A6B30") if r4 else ("#5E8A34", "#789E40")), rough=0.5, dent=0.012, depth=0.0006, sss=0.15),
        leaf_b=ck.clay("leaf_b", *(("#46692D", "#557436") if r4 else ("#7E9E3E", "#98AC48")), rough=0.5, dent=0.012, depth=0.0006, sss=0.15),
        leaf_r=ck.clay("leaf_r", "#9C3A2C", "#B5503A", rough=0.5, dent=0.012, depth=0.0006, sss=0.15),
        lingon=ck.clay("lingon", "#3F6A34", "#557F40", rough=0.45, dent=0.01, depth=0.0005),
        heath_stem=ck.clay("heath_stem", "#5A4636", "#6E5844", rough=0.8, dent=0.01, depth=0.0004),
        heath_leaf=ck.clay("heath_leaf", *(("#5E6A3C", "#6E6048") if r4 else ("#566A3A", "#76824A")), rough=0.7, dent=0.01, depth=0.0004, sss=0.08),
        lichen=ck.clay("lichen", "#8E9682", "#B4B8A4", rough=0.9, dent=0.004, depth=0.0006, sss=0.1, vary=0.8),
        grass=ck.clay("grass", *lk.get("grass_hex", ("#A3AB5C", "#CDBF7E")), rough=0.6, dent=0.02, depth=0.0003, vary=0.9),
        cone=ck.clay("cone", *lk.get("cone_hex", ("#6E4A2E", "#8B5F3A")), rough=0.65, dent=0.01, depth=0.0008),
        needle=ck.clay("needle", "#8A5E3C", "#B07E52", rough=0.7, dent=0.01, depth=0.0002, vary=0.9),
        needle_old=ck.clay("needle_old", "#6A5440", "#857664", rough=0.8, dent=0.01, depth=0.0002, vary=0.9),
        floor_twig=ck.clay("floor_twig", "#4E4034", "#6E5C4A", rough=0.85, dent=0.01, depth=0.0004),
        birch_y=ck.clay("birch_y", "#D6C463", "#E2D074", rough=0.55, dent=0.012, depth=0.0005),
        birch_o=ck.clay("birch_o", "#B4975C", "#C4A86C", rough=0.55, dent=0.012, depth=0.0005),
        birch_b=ck.clay("birch_b", "#7F5434", "#98673E", rough=0.55, dent=0.012, depth=0.0005),
        birch_g=ck.clay("birch_g", "#6A5E4E", "#857866", rough=0.6, dent=0.012, depth=0.0005),   # birch r2: grey-brown old leaves [p]
        stumpwood=ck.clay("stumpwood", *(("#584E44", "#776A5C") if lk.get("stump_grey") else ("#6A4A35", "#7E5B40")), rough=0.85, dent=0.06 if lk.get("stump_grey") else 0.04, depth=0.006 if lk.get("stump_grey") else 0.003),
        stone=ck.clay("stone", "#77746D", "#949088", rough=0.8, dent=0.05, depth=0.004, vary=0.7),
    )
    if lk.get("r5"):   # r5 (critics): needle crowns; lichen cream-grey; heather olive / purple-brown; glossier lingonberry [p]
        T.update(crown_pine=crown_needles(lk),
                 lichen=ck.clay("lichen", "#A8A290", "#C8C3AF", rough=0.9, dent=0.004, depth=0.0006, sss=0.1, vary=0.8),
                 heath_leaf=ck.clay("heath_leaf", "#47522E", "#5E4A48", rough=0.7, dent=0.01, depth=0.0004, sss=0.08),
                 heath_stem=ck.clay("heath_stem", "#4A3A2E", "#5E4A3A", rough=0.8, dent=0.01, depth=0.0004),
                 lingon=ck.clay("lingon", "#2E5228", "#3E6634", rough=0.25, dent=0.01, depth=0.0005),
                 sapling=ck.clay("sapling", "#2E4424", "#40582E", rough=0.7, dent=0.01, depth=0.0004, sss=0.08))
    if not photo:
        crown_gaps(T["crown_pine"], 0.6)
    crown_gaps(T["crown_spruce"], *lk.get("spruce_gaps", (0.6,)))     # the pano's CROWN_HOLE 0.6; birch r2: finer (big holes = blotches) [p]
    crown_gaps(T["crown_birch"], *lk.get("birch_gaps", (0.62, 7.0) if lk.get("r4") else (0.56, 1.1)), big=lk.get("birch_big_gap"))   # birch r2: finer, fewer holes (big holes read as camouflage blotches) [p]   # r4: 3-6 cm-ish leaf texture, not trunk-wide cards
    return T


# ------------------------------------------------------------------ ground (crisp_forest_pano.py 222-250, 630-660)
def make_ground(TX, TY, TR, mounds, lk):
    def parts(x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        broad = lk["broad"] * NZ[0](x / 8.0, y / 8.0) + lk["slope"] * np.maximum(y, 0) * (1 + 0.15 * NZ[7](x / 20, y / 20))
        if lk.get("slope_far"):   # birch r2: the far slope rises steeper, so the ground (not sky) reaches the frame top [p]
            broad = broad + lk["slope_far"][1] * np.maximum(y - lk["slope_far"][0], 0)
        if lk.get("slope_x"):     # birch r3 (critic: the slope did not read): the hill also rises across the frame [p]
            sx, y0_, y1_ = lk["slope_x"]
            broad = broad + sx * x * np.clip((y - y0_) / (y1_ - y0_), 0, 1)
        hum = lk["hum"] * softplus(NZ[1](x / 1.9, y / 1.9), 5.0)
        cush = lk["cush"] * softplus(NZ[2](x / 0.75, y / 0.75), 6.0)
        lump = 0.012 * NZ[3](x / 0.22, y / 0.22) + 0.005 * NZ[11](x / 0.06, y / 0.06)
        mound = np.zeros_like(x)
        a, k = lk["tmound"]
        for tx, ty, tr in zip(TX, TY, TR):
            mound = mound + (a + k * tr) * np.exp(-((x - tx) ** 2 + (y - ty) ** 2) / 0.85 ** 2)
        for mx, my, mh, mr in mounds:
            mound = mound + mh * np.exp(-((x - mx) ** 2 + (y - my) ** 2) / mr ** 2)
        return broad, hum, cush, lump, mound

    def h(x, y):
        return sum(parts(x, y))

    def relief(x, y):
        b, hm, c, l, m = parts(x, y)
        return np.clip((hm / lk["hum"] * 0.65 + c / lk["cush"] * 0.35 - 0.08) / 0.75, 0, 1)
    return h, relief


def build_ground(coll, mat, gh, relief, TX, TY, TR, piles, lk, logs=()):
    def attrs(X, Y):
        rel = relief(X, Y)
        d2 = np.full(X.shape, 1e9)
        con = np.zeros(X.shape)
        for tx, ty, tr in zip(TX, TY, TR):
            dd = (X - tx) ** 2 + (Y - ty) ** 2
            d2 = np.minimum(d2, dd - (tr + 0.1) ** 2)
            con = np.maximum(con, np.exp(-np.maximum(np.sqrt(dd) - tr * 1.2, 0) / 0.25))
        lit = np.exp(-np.maximum(d2, 0) / 0.9 ** 2) * 0.9
        lit = np.maximum(lit, np.clip((NZ[4](X / 2.6, Y / 2.6) - lk["duff_cut"]) * 3.0, 0, 1) * 0.85)
        for px, py, pr in piles:
            lit = np.maximum(lit, np.exp(-((X - px) ** 2 + (Y - py) ** 2) / pr ** 2))
        for a, b, r in logs:                      # r2: dark contact gap + needle litter piled along every log [p]
            d = b - a
            t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
            dl = np.sqrt((X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2)
            con = np.maximum(con, np.exp(-np.maximum(dl - r * 0.85, 0) / 0.06))
            lit = np.maximum(lit, 0.85 * np.exp(-np.maximum(dl - r, 0) / 0.3))
        lit *= np.clip(1.25 - rel, 0, 1)
        return rel, lit, con
    ys = [-3.0]
    while ys[-1] < 82:
        ys.append(ys[-1] + 0.022 + 0.0085 * max(ys[-1], 0))
    ys = np.array(ys)
    NC = 380
    u = np.linspace(-1, 1, NC)
    X = (3.6 + 0.47 * np.maximum(ys, 0))[:, None] * u[None, :]
    Y = ys[:, None] + 0 * u[None, :]
    rel, lit, con = attrs(X, Y)
    A = Acc()
    A.add(np.stack([X, Y, gh(X, Y)], -1).reshape(-1, 3), fl.grid_faces(len(ys), NC, False), 0,
          relief=rel.ravel(), litter=lit.ravel(), contact=con.ravel())
    ob = A.build("ground", coll, [mat])
    xs, ys2 = np.arange(-80, 80.01, 0.8), np.arange(-15, 112.01, 0.8)     # ffs: a coarse skirt under the fill trees
    X, Y = np.meshgrid(xs, ys2)
    rel, lit, con = attrs(X, Y)
    A = Acc()
    A.add(np.stack([X, Y, gh(X, Y) - 0.04], -1).reshape(-1, 3), fl.grid_faces(len(ys2), len(xs), False), 0,
          relief=rel.ravel(), litter=lit.ravel(), contact=con.ravel())
    A.build("ground_skirt", coll, [mat])
    log("CHECK ground verts", len(ob.data.vertices), "rows", len(ys))
    return lit


def duff_at(x, y, lk):
    return np.clip((NZ[4](x / 2.6, y / 2.6) - lk["duff_cut"]) * 3.0, 0, 1)


# ------------------------------------------------------------------ trees (crisp_forest_pano.py 694-866)
def add_tree(A, sp, x0, y0, r0, seed, dist, inview, near, gh):
    p = SPECIES[sp]
    pine = p["kind"] == "pine"
    spire = p["kind"] == "spire"      # birch_slope r1: Norway spruce on the pano's own spruce rules [p]
    H = p["H"]
    trng = random.Random(seed)
    yrng = random.Random(seed * 31 + 7)
    young = spire and _LK.get("spruce_young") and seed >= 5000 and dist > _LK.get("low_far", 12.0) and (yrng.random() < _LK["spruce_young_p"] or dist < _LK.get("spruce_young_d", 0.0))
    if young:   # birch r3: a young whole spruce cone with its leader in frame, not a wall of skirts [p]
        Hy = yrng.uniform(*_LK["spruce_young"])
        H = Hy / 0.92
    z0 = float(gh(np.array([x0]), np.array([y0]))[0])
    segs = (20 if dist < 14 else 12) if inview else 8
    zs = np.concatenate([np.linspace(-0.35, 1.2, 9), np.linspace(1.6, H * 0.92, 14)])
    la, lm = trng.uniform(0, 6.28), math.tan(math.radians(trng.uniform(*_LK.get("lean", (1, 3) if _LK.get("r4") else (0, 4)))))    # r2: lean 0-4 deg (critic) [p]
    lean = (lm * math.cos(la), lm * math.sin(la))
    nb = trng.choice((4, 5, 6))
    ph = trng.uniform(0, 6.28)
    fk = 0.55 if (pine or spire) else 0.35

    def warp(X, Y, Z, th, r, z):
        zc = np.maximum(z, 0)
        taper = 1 - 0.6 * zc / H
        flare = 1 + fk * np.exp(-zc / 0.3) * (0.6 + 0.4 * np.maximum(0, np.cos(nb * th + ph)) ** 2)
        wob = 1 + 0.035 * np.sin(3 * th + ph + z * 0.7) + 0.02 * np.sin(7 * th + z * 2.1)
        R = r0 * taper * flare * wob
        return x0 + R * np.cos(th) + lean[0] * zc, y0 + R * np.sin(th) + lean[1] * zc, z0 + Z
    V, F = lathe(np.ones(len(zs)), zs, segs, warp)
    tid = trng.random()
    zl = np.repeat(np.maximum(zs, 0), segs)
    acc = A["pine_bark" if pine else "spruce_bark" if spire else "birch_bark"]
    acc.add(V, F, 0, tid=tid, hz=zl / H, zl=zl)
    c = p["crown"]
    if spire:  # crisp_forest_pano build_trees: tiers of drooping clay skirts (lower ones drooping, tell)
        zb, zt, Rb = trng.uniform(*c["zb"]), trng.uniform(*c["zt"]), trng.uniform(*c["Rb"])
        if _LK.get("spruce_zb_far") and seed >= 5000 and dist > _LK["low_far"]:   # birch r2: skirts near the ground, wider [p]
            zb, Rb = trng.uniform(*_LK["spruce_zb_far"]), Rb * 1.6
        if young:
            zb, zt, Rb = yrng.uniform(0.1, 0.45), Hy * 1.03, Hy * yrng.uniform(0.26, 0.34)
        zz = np.linspace(zb, zt, 30)
        u = (zz - zb) / (zt - zb)
        saw = (u * trng.randint(*c["tiers"])) % 1.0
        rr = Rb * (1 - u) ** 0.85 * (0.72 + 0.28 * saw ** 1.8) + 0.05
        zz = zz - c["droop"] * saw ** 2 * (1 - u)

        def swarp(X, Y, Z, th, r, z):
            k = 1 + 0.12 * np.sin(5 * th + ph + z) + 0.08 * np.sin(11 * th + 2 * z)
            return x0 + X * k + lean[0] * z, y0 + Y * k + lean[1] * z, z0 + Z
        V, F = lathe(rr, zz, 14, swarp)
        A["crown_spruce"].add(V, F, 0, crown=1.0)
        puffs, cm = [], "crown_spruce"
    elif pine:   # domed / flat-topped crown high on the bare trunk (tell), a few clumps round it, limbs into it
        zb, zt, Rb = trng.uniform(*_LK.get("crown_zb", c["zb"])), trng.uniform(*_LK.get("crown_zt", c["zt"])), trng.uniform(*c["Rb"])
        if _LK.get("r5") and trng.random() < _LK["crown_low_p"]:   # r5: ~40 % of pines crown from 6.5-9 m (critic) [p]
            zb = trng.uniform(*_LK["crown_zb_low"])
            zt = zb + trng.uniform(5.5, 8.0)
        puffs = [(0.0, 0.0, zb, zt, Rb)]
        if _LK.get("r5"):   # r5: a smaller dome plus flat needle pads at the limb ends, not one ball [p]
            puffs = [(0.0, 0.0, zb + 0.35 * (zt - zb), zt, Rb * 0.72)]
            for k in range(trng.randint(5, 8) if dist < 40 else 3):
                a, d = trng.uniform(0, 6.28), Rb * trng.uniform(0.35, 0.9)
                z_ = trng.uniform(zb, zb + 0.75 * (zt - zb))
                puffs.append((math.cos(a) * d, math.sin(a) * d, z_, z_ + (zt - zb) * trng.uniform(0.16, 0.28), Rb * trng.uniform(0.3, 0.5)))
        for k in range(0 if _LK.get("r5") else trng.randint(2, 4)):
            a = trng.uniform(0, 6.28)
            d = Rb * trng.uniform(0.45, 0.8)
            z_ = trng.uniform(zb - 0.8, zb + 0.4 * (zt - zb))
            puffs.append((math.cos(a) * d, math.sin(a) * d, z_, z_ + (zt - zb) * trng.uniform(0.4, 0.6), Rb * trng.uniform(0.4, 0.6)))
        cm = "crown_pine"
    else:      # narrow crown (tell), long, from low on the trunk
        zb, zt, Rb = H * trng.uniform(*_LK.get("birch_zb", (0.32, 0.42))), H * trng.uniform(0.9, 1.0), trng.uniform(1.4, 2.0)
        if _LK.get("birch_zb_far") and dist > _LK["birch_low_far"]:   # game birches too: crowns well above their feet   # birch r2: crowns down into the frame [p]
            zb = trng.uniform(*_LK["birch_zb_far"])
        puffs = [(0.0, 0.0, zb, zt, Rb)]
        cm = "crown_birch"
    for dx, dy, a_, b_, R_ in puffs:
        aa = np.linspace(0.08, np.pi, 16)
        top_flat = c.get("flat", 0.0) if pine else 0.0
        zz = a_ + (b_ - a_) * (1 - np.cos(aa)) / 2
        zz = np.where(zz > a_ + 0.6 * (b_ - a_), zz - top_flat * (zz - a_ - 0.6 * (b_ - a_)) * 0.6, zz)
        rr = R_ * np.sin(aa) ** (0.8 if pine else 0.65) * (1 - (0 if pine else 0.25) * (1 - np.cos(aa)) / 2) + 0.05
        cx, cy = x0 + dx + lean[0] * a_, y0 + dy + lean[1] * a_

        def cwarp(X, Y, Z, th, r, z, cx=cx, cy=cy):
            k = 1 + 0.18 * np.sin(5 * th + ph + z) + 0.1 * np.sin(11 * th + 2 * z) + 0.08 * np.sin(3 * z + th)
            return cx + X * k, cy + Y * k, z0 + Z
        V, F = lathe(rr, zz, 14, cwarp)
        A[cm].add(V, F, 0, crown=1.0)
    if inview and dist < 40 and not spire:   # limbs from the trunk into the crown (seen through the gaps)
        for k in range(trng.randint(4, 7) if pine else trng.randint(5, 8)):
            a = trng.uniform(0, 6.28)
            z_ = trng.uniform(zb - (0.6 if pine else 0.0), zb + 0.5 * (zt - zb))
            L_ = Rb * trng.uniform(0.6, 1.0)
            up = trng.uniform(0.25, 0.7) if pine else trng.uniform(0.5, 0.9)
            p0 = np.array([x0 + lean[0] * z_, y0 + lean[1] * z_, z0 + z_])
            d = np.array([math.cos(a), math.sin(a), up])
            pts = [p0 + d * L_ * s / 4 + np.array([0, 0, (-0.25 * L_ * (s / 4) ** 2) if not pine else 0.0]) for s in range(5)]
            rb = r0 * (1 - 0.6 * z_ / H) * (0.35 if pine else 0.25)
            V, F = tube(pts, np.geomspace(rb, rb * 0.3, 5), 6)
            acc.add(V, F, 0, tid=tid, hz=np.full(len(V), 0.8), zl=np.full(len(V), 9.0))
    if near and spire:   # crisp_forest_pano: dense fine dead twig whorls low, sparser and stouter higher, side twigs
        z = trng.uniform(0.35, 0.7)
        ztop = min(zb - 0.3, 9.5)
        while z < ztop:
            low = z < 2.6
            n = trng.randint(4, 7) if low else trng.randint(2, 4)
            a0 = trng.uniform(0, 6.28)
            rz = r0 * (1 - 0.6 * z / H)
            for k in range(n):
                a = a0 + 2 * math.pi * k / n + trng.uniform(-0.5, 0.5)
                Lt = trng.uniform(0.18, 0.75) * (1.0 if low else 1.25) * trng.choice((1.0, 1.0, 0.55))
                dip = math.radians(trng.uniform(2, 38))
                d = np.array([math.cos(a) * math.cos(dip), math.sin(a) * math.cos(dip), -math.sin(dip)])
                p0 = np.array([x0 + lean[0] * z + rz * 0.85 * math.cos(a), y0 + lean[1] * z + rz * 0.85 * math.sin(a), z0 + z])
                pts = [p0]
                for s_ in range(1, 6):
                    j = np.array([trng.uniform(-1, 1), trng.uniform(-1, 1), trng.uniform(-1, 0.6)]) * 0.04 * Lt
                    pts.append(p0 + d * Lt * s_ / 5 + j + np.array([0, 0, -0.12 * Lt * (s_ / 5) ** 2]))
                rb = (0.0045 + 0.007 * Lt) * (0.85 if low else 1.2) * trng.uniform(0.75, 1.25)
                V, F = tube(pts, np.geomspace(rb, 0.0012, 6), 5)
                A["twig"].add(V, F, 0)
                for _ in range(trng.randint(2, 4) if low else trng.randint(0, 2)):
                    s_ = trng.uniform(0.25, 0.85)
                    q = p0 + (pts[-1] - p0) * s_
                    side = np.cross(d, [0, 0, 1])
                    side /= np.linalg.norm(side) + 1e-9
                    dd = d * 0.6 + side * trng.choice((-1, 1)) * 0.8 + np.array([0, 0, trng.uniform(-0.3, 0.25)])
                    dd /= np.linalg.norm(dd)
                    l2 = trng.uniform(0.04, 0.16) * (1 - s_ * 0.5)
                    V, F = tube([q, q + dd * l2 * 0.5, q + dd * l2], [rb * 0.45, rb * 0.3, 0.0007], 4)
                    A["twig"].add(V, F, 0)
            z += trng.uniform(0.09, 0.17) if low else trng.uniform(0.3, 0.55)
    elif near:   # pano twig whorls, thinned: pine = a few short dead stubs (bare lower trunk), birch = thin drooping twigs
        z = trng.uniform(1.6, 2.6) if pine else trng.uniform(1.2, 2.0)
        ztop = zb - 0.4
        while z < ztop:
            for k in range(trng.randint(1, 3) if pine else trng.randint(0, 3)):     # r2: pine 1-3 stubs per whorl
                a = trng.uniform(0, 6.28)
                Lt = trng.uniform(0.06, 0.3) if pine else trng.uniform(0.2, 0.7)
                dip = math.radians(trng.uniform(-10, 25) if pine else trng.uniform(-30, 10))
                d = np.array([math.cos(a) * math.cos(dip), math.sin(a) * math.cos(dip), -math.sin(dip)])
                rz = r0 * (1 - 0.6 * z / H)
                p0 = np.array([x0 + lean[0] * z + rz * 0.85 * math.cos(a), y0 + lean[1] * z + rz * 0.85 * math.sin(a), z0 + z])
                pts = [p0]
                for s_ in range(1, 6):
                    j = np.array([trng.uniform(-1, 1), trng.uniform(-1, 1), trng.uniform(-1, 0.6)]) * 0.04 * Lt
                    droop = np.array([0, 0, -(0.12 if pine else 0.45) * Lt * (s_ / 5) ** 2])
                    pts.append(p0 + d * Lt * s_ / 5 + j + droop)
                rb = (0.006 + 0.012 * Lt) * trng.uniform(0.75, 1.25) if pine else 0.004 + 0.004 * Lt
                V, F = tube(pts, np.geomspace(rb, 0.0012, 6), 5)
                A["twig"].add(V, F, 0)
            z += trng.uniform(0.5, 1.1) if pine else trng.uniform(0.4, 0.9)
    if dist < 22:   # root flares running out into the moss, half buried (pano)
        nr = trng.randint(4, 6) if (pine or spire) else trng.randint(3, 5)
        for k in range(nr):
            a = ph + 2 * math.pi * k / nr + trng.uniform(-0.35, 0.35)
            Lr = trng.uniform(0.18, 0.42) * (0.6 + 2.5 * r0) * (1.0 if (pine or spire) else 0.7)
            u = np.linspace(0, 1, 9)
            px = x0 + math.cos(a) * (r0 * 0.8 + Lr * u)
            py = y0 + math.sin(a) * (r0 * 0.8 + Lr * u)
            rr = r0 * 0.5 * (1 - u) ** 0.8 + 0.01
            pz = gh(px, py) - 0.45 * rr
            pz[0] = max(pz[0], z0 + 0.05)
            V, F = tube(np.c_[px, py, pz], rr, 7)
            acc.add(V, F, 0, tid=trng.random(), hz=np.zeros(len(V)), zl=np.zeros(len(V)))
    return zb


def dart_fill(vp, weights, game_v, rng, spacing, max_n=700, clump=0.0, ymin=None):
    """stand_scene.dart_fill (the pano dart rule) with per-species weights: fill trees in a wedge in front of the
    camera, never within 11 m of the stand middle (the game's own trees and hide checks rule there)."""
    sy, cy = math.sin(vp["yaw"]), math.cos(vp["yaw"])
    cx_v, cy_v = -vp["x"] * cy + vp["z"] * sy, -vp["x"] * sy - vp["z"] * cy
    cell = {}

    def key(x, y):
        return int(math.floor(x / spacing)), int(math.floor(y / spacing))

    def free(x, y):
        kx, ky = key(x, y)
        return all((x - a) ** 2 + (y - b) ** 2 >= spacing ** 2
                   for ix in (kx - 1, kx, kx + 1) for iy in (ky - 1, ky, ky + 1) for a, b in cell.get((ix, iy), ()))
    for x, y, _ in game_v:
        cell.setdefault(key(x, y), []).append((x, y))
    kinds, w = list(weights), list(weights.values())
    out = []
    for _ in range(60000):
        if len(out) >= max_n:
            break
        y = rng.uniform(-12 if ymin is None else ymin, _LK.get("fill_ymax", 76))
        hw = 9 + 0.45 * max(y, 0)
        x = rng.uniform(-hw - 14, hw + 14)
        if math.hypot(x - cx_v, y - cy_v) < 11.0 or (y < 3.6 and abs(x) < 1.8) or not free(x, y):
            continue
        if clump and rng.random() > 1 - clump + clump * float(np.clip(0.5 + 0.9 * NZ[12](np.array([x / 7.0]), np.array([y / 7.0]))[0], 0, 1)):
            continue                              # r2: clumps and gaps, not an even net [p]
        cell.setdefault(key(x, y), []).append((x, y))
        out.append((rng.choices(kinds, w)[0], x, y, rng.uniform(*_LK.get("fill_r", (0.12, 0.26)))))
    return out


# ------------------------------------------------------------------ prototypes (crisp_forest_pano.py 880-1027)
def bilberry(seed, h, mats, red, coll):
    r = random.Random(seed)
    acc = Acc()
    lf, lfF = leaf_mesh(1.0, 0.6, cup=0.3, bend=0.15, segs=6, rings=4)
    pts = [np.array([0, 0, -0.03])]
    for s_ in range(1, 5):
        pts.append(np.array([r.uniform(-0.015, 0.015) * s_, r.uniform(-0.015, 0.015) * s_, h * s_ / 4]))
    stems = [(pts, 0.0034)]
    for b in range(r.randint(5, 7)):
        z = h * r.uniform(0.3, 0.9)
        a = r.uniform(0, 6.28)
        q = np.array([pts[2][0] * z / h * 2, pts[2][1] * z / h * 2, z])
        ln = r.uniform(0.06, 0.13) * (1.2 - z / h * 0.5)
        d = np.array([math.cos(a) * 0.8, math.sin(a) * 0.8, 0.55])
        mid = q + d * ln * 0.5 + np.array([r.uniform(-.012, .012), r.uniform(-.012, .012), 0])
        stems.append(([q, mid, q + d * ln + np.array([0, 0, -0.012])], 0.0024))
    for si, (pts_, rad) in enumerate(stems):
        V, F = tube(pts_, np.linspace(rad, rad * 0.5, len(pts_)), 5)
        acc.add(V, F, 0)
        P = np.array(pts_)
        nl = (10 if si == 0 else 11) * (2 if _LK.get("bil_leaf") else 1)   # r4: twice the leaves at half the size
        for k in range(nl):
            s_ = 0.25 + 0.75 * k / (nl - 1)
            seg = min(int(s_ * (len(P) - 1)), len(P) - 2)
            q = P[seg] + (P[seg + 1] - P[seg]) * (s_ * (len(P) - 1) - seg)
            a = r.uniform(0, 6.28)
            M = frame(q, (math.cos(a), math.sin(a), r.uniform(0.1, 0.55)), roll=r.uniform(-0.6, 0.6))
            mi = 3 if r.random() < red else (2 if r.random() < 0.3 else 1)
            acc.add(xform(lf * r.uniform(*_LK.get("bil_leaf", (0.028, 0.04))), M), lfF, mi)
    return acc.build(f"bil_{seed}", coll, mats)


def lingonberry(seed, h, mats, coll):
    r = random.Random(seed)
    acc = Acc()
    lf, lfF = leaf_mesh(1.0, 0.6, cup=0.35, bend=0.05)
    pts = [np.array([0, 0, -0.02]), np.array([r.uniform(-.01, .01), r.uniform(-.01, .01), h * 0.5]),
           np.array([r.uniform(-.015, .015), r.uniform(-.015, .015), h])]
    V, F = tube(pts, [0.0025, 0.002, 0.0015], 5)
    acc.add(V, F, 0)
    for k in range(26):
        z = h * (0.15 + 0.85 * k / 26)
        a = k * 2.4
        M = frame((pts[1][0] * z / h, pts[1][1] * z / h, z), (math.cos(a), math.sin(a), 0.15), roll=r.uniform(-0.3, 0.3))
        acc.add(xform(lf * r.uniform(0.018, 0.024), M), lfF, 1)
    return acc.build(f"lin_{seed}", coll, mats)


def heather(seed, h, mats, coll):
    """ffs: a heather sprig: 9-14 thin woody stems leaning out, the upper 70 % beaded with tiny scale-leaf shoots [p]."""
    r = random.Random(seed)
    acc = Acc()
    bV, bF = ellipsoid(5, 3)
    for b in range(r.randint(9, 14)):
        a = r.uniform(0, 6.28)
        lean = r.uniform(0.1, 0.55)
        L = h * r.uniform(0.6, 1.0)
        pts = [np.array([0, 0, -0.02])]
        for s in range(1, 5):
            u = s / 4
            pts.append(np.array([math.cos(a) * lean * L * u + r.uniform(-.008, .008),
                                 math.sin(a) * lean * L * u + r.uniform(-.008, .008), L * u * (1 - 0.15 * lean * u)]))
        V, F = tube(pts, np.linspace(0.0022, 0.0008, 5), 4)
        acc.add(V, F, 0)
        P = np.array(pts)
        for k in range(16):
            u = 0.3 + 0.7 * k / 15
            seg = min(int(u * 4), 3)
            q = P[seg] + (P[seg + 1] - P[seg]) * (u * 4 - seg)
            for _ in range(2):
                o = np.array([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.3, 0.6)]) * 0.004
                s3 = np.array([0.0028, 0.0028, 0.006]) * r.uniform(0.7, 1.2) * (1.2 - 0.4 * u)
                acc.add(bV * s3 + q + o, bF, 1)
    return acc.build(f"hea_{seed}", coll, mats)


def lichen_cushion(seed, mat, coll):
    """r4: a Cladonia cushion (eye_level_05: pale grey-green reindeer lichen in patches): 120-180 tiny branched beads
    heaped in a 6-12 cm dome [p]."""
    r = random.Random(seed)
    acc = Acc()
    bV, bF = ellipsoid(5, 3)
    R = r.uniform(0.03, 0.06)
    for _ in range(r.randint(120, 180)):
        a, d = r.uniform(0, 6.28), R * math.sqrt(r.random())
        z = 0.035 * (1 - (d / R) ** 2) * r.uniform(0.6, 1.1)
        q = np.array([math.cos(a) * d, math.sin(a) * d, z])
        for k in range(3):
            o = np.array([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.2, 1)]) * 0.005
            acc.add(bV * np.array([0.0035, 0.0035, 0.005]) * (1.7 if _LK.get("r5") else 1.0) * r.uniform(0.7, 1.3) + q + o, bF, 0)
    return acc.build(f"lic_{seed}", coll, [mat])


def grass_tuft(seed, coll, mat):
    r = random.Random(seed)
    acc = Acc()
    for _ in range(r.randint(32, 48)):
        a = r.uniform(0, 6.28)
        L = r.uniform(0.12, 0.28)
        out = r.uniform(0.15, 0.6)
        pts = [(math.cos(a) * L * out * (s / 4) ** 1.4 + r.uniform(-.004, .004), math.sin(a) * L * out * (s / 4) ** 1.4,
                L * (s / 4 - 0.45 * out * (s / 4) ** 2) - 0.02) for s in range(5)]
        V, F = tube(pts, np.linspace(0.0024, 0.0006, 5), 3)
        acc.add(V, F, 0)
    return acc.build(f"grass_{seed}", coll, [mat])


def cone_proto(seed, coll, mat, k=1.0, rk=1.0):
    r = random.Random(seed)
    L = r.uniform(0.10, 0.14) * k
    zz = np.linspace(0, L, 40)
    u = zz / L
    R = 0.021 * (k ** 0.5 if k < 1 else 1.0) * rk
    rr = R * np.sin(np.pi * np.clip(u * 0.92 + 0.04, 0, 1)) ** 0.7 + 0.002

    def warp(X, Y, Z, th, rad, z):
        s_ = (8 * th / (2 * np.pi) + z / (0.0105 * k)) % 1.0
        kk = 1 + 0.34 * s_ ** 2.2 * np.clip(rad / (0.008 * k), 0, 1)
        return X * kk, Y * kk, Z
    V, F = lathe(rr, zz, 28, warp)
    V = V[:, [2, 0, 1]]
    V[:, 0] -= L / 2
    V[:, 2] += R * 0.5
    acc = Acc()
    acc.add(V, F, 0)
    return acc.build(f"cone_{seed}", coll, [mat])


def birch_leaf(seed, mat, coll):
    r = random.Random(seed)
    lf, F = leaf_mesh(1.0, 0.72, cup=0.35 + r.uniform(0, 0.3), bend=-0.15, segs=10, rings=6)
    acc = Acc()
    acc.add(lf * r.uniform(0.05, 0.07) - np.array([0.03, 0, 0]), F, 0)
    return acc.build(f"birchleaf_{seed}", coll, [mat])


def needle_mat(seed, mats, coll):
    """ffs: a 14 cm patch of fallen Scots pine needles lying in pairs (the pair = trees.json tell; length 3.5-6 cm,
    count and colours [p]), a quarter of them old grey ones."""
    r = np.random.RandomState(seed)
    acc = Acc()
    for k in range(70):
        c = r.uniform(-0.07, 0.07, 2)
        a = r.uniform(0, 2 * math.pi)
        ln = r.uniform(0.035, 0.06)
        z = r.uniform(0.001, 0.01)
        mi = 1 if r.random() < 0.25 else 0
        for spread in (-1, 1):
            a2 = a + spread * r.uniform(0.06, 0.3)
            d = np.array([math.cos(a2), math.sin(a2)])
            P = np.array([[*(c + d * ln * t), z + 0.004 * math.sin(math.pi * t) * r.uniform(-1, 1.5)] for t in (0.0, 0.5, 1.0)])
            V, F = tube(P, [0.0009, 0.0008, 0.0004], 3)
            acc.add(V, F, mi)
    return acc.build(f"needles_{seed}", coll, mats)


def floor_twig(seed, mat, coll):
    r = random.Random(seed)
    acc = Acc()
    a = r.uniform(0, 6.28)
    L = r.uniform(0.1, 0.38)
    u = np.linspace(0, 1, 5)
    P = np.c_[np.cos(a) * L * u + np.array([r.gauss(0, 0.008) for _ in u]), np.sin(a) * L * u + np.array([r.gauss(0, 0.008) for _ in u]),
              0.004 + 0.01 * np.sin(np.pi * u) * r.uniform(0, 1)]
    rad = r.uniform(0.002, 0.005) * np.linspace(1, 0.5, 5)
    V, F = tube(P, rad, 4)
    acc.add(V, F, 0)
    for _ in range(r.randint(1, 3)):
        q = P[r.randint(1, 3)]
        b = a + r.choice((-1, 1)) * r.uniform(0.5, 1.1)
        l2 = r.uniform(0.03, 0.1)
        V, F = tube([q, q + [math.cos(b) * l2 * 0.5, math.sin(b) * l2 * 0.5, 0.003], q + [math.cos(b) * l2, math.sin(b) * l2, 0.004]],
                    [rad[1] * 0.6, rad[1] * 0.45, 0.0008], 3)
        acc.add(V, F, 0)
    return acc.build(f"twig_{seed}", coll, [mat])


# ------------------------------------------------------------------ scatter (crisp_forest_pano.py 1031-1110)
def jitter_grid(y0, y1, step, prob_fn, seed):
    r = np.random.RandomState(seed)
    pts = []
    for y in np.arange(y0, y1, step):
        hw = 1.9 + 0.36 * max(y, 0)
        xs = np.arange(-hw, hw, step)
        pts.append(np.stack([xs + r.uniform(-.45, .45, len(xs)) * step, np.full(len(xs), y) + r.uniform(-.45, .45, len(xs)) * step], 1))
    P = np.concatenate(pts)
    return P[r.random_sample(len(P)) < prob_fn(P[:, 0], P[:, 1])]


def build(layout, view=0, mode="preview", season="summer", fill=True):
    st = layout["stand_layout"]
    vp = next(v for v in st["viewpoints"] if v["index"] == view)
    lk = LOOK.get(layout["ground"], LOOK["conifer"])
    _LK.clear()
    _LK.update(lk)
    cam, target = fl.hunt_camera("cam_view%d" % view)
    coll = fl.collection("STAND")
    rng = random.Random(1000 + view)
    game_v = [(*fc.to_view(t["x"], t["z"], vp), t["r"]) for t in st["trees"]]
    kinds = [t["kind"] for t in st["trees"]]
    weights = {k: lk["fill_w"].get(k, w) for k, w in zip([k for k in layout["trees_kinds"] if k in SPECIES], (1.0, 0.7, 0.5, 0.4))}
    fills = dart_fill(vp, weights, game_v, rng, lk["spacing"], clump=lk.get("clump", 0.0)) if fill else []
    if fill and lk.get("r5"):   # r5 (critics): a 3x denser far trunk band into the haze; no far white birch poles [p]
        fills += dart_fill(vp, lk.get("far_w", {"scots_pine": 1.0}), game_v + [(x, y, r) for _, x, y, r in fills], random.Random(2000 + view),
                           lk["far_spacing"], max_n=600, clump=0.3, ymin=lk["far_y"])
        fills = [(lk.get("far_sp", "scots_pine") if k == "silver_birch" and math.hypot(x, y) > lk["birch_max"] else k, x, y, r) for k, x, y, r in fills]
    allt = [(k, x, y, r, 1 + t["id"] * 7) for k, t, (x, y, r) in zip(kinds, st["trees"], game_v)] + \
           [(k, x, y, r, 5000 + i) for i, (k, x, y, r) in enumerate(fills)]
    allt = [t for t in allt if t[0] in SPECIES]
    TX, TY, TR = (np.array([t[i] for t in allt]) for i in (1, 2, 3))
    # props: mounds into the ground, leaf piles into the litter (+ needles), the rest as objects below
    mounds, piles, props = [], [], []
    for p in st["props"]:
        x, y = fc.to_view(p["x"], p["z"], vp)
        if p["kind"] == "mound":
            mounds.append((x, y, 0.35 * p["size"], 1.6 * p["size"]))
        elif p["kind"] == "leafpile":
            piles.append((x, y, 0.35 + 0.5 * p["size"]))
        else:
            props.append((p, x, y))
    gh, relief = make_ground(TX, TY, TR, mounds, lk)
    T = materials(lk)
    logs_g = [(np.array(fc.to_view(lg["ax"], lg["az"], vp)), np.array(fc.to_view(lg["bx"], lg["bz"], vp)), lg["r"]) for lg in st["logs"]]
    build_ground(coll, T["moss"], gh, relief, TX, TY, TR, piles, lk, logs_g)

    A = {k: Acc() for k in ("pine_bark", "birch_bark", "spruce_bark", "twig", "crown_pine", "crown_birch", "crown_spruce")}
    nnear = 0
    for k, x, y, r, seed in allt:
        dist = math.hypot(x - CAM_XY[0], y - CAM_XY[1])
        ang = abs(math.atan2(x, y + 0.33))
        near = dist < 34 and ang < math.radians(32)
        nnear += near
        add_tree(A, k, x, y, r, seed, dist, ang < math.radians(40), near, gh)
    for k, acc in A.items():
        if acc.V:
            acc.build(k, coll, [T[k]])
    log("CHECK trees %d game + %d fill (%d near, twigs/roots)" % (len(game_v), len(fills), nnear))

    # logs (the game's) on the pano fallen-branch rule: seated, sagging over hollows, stubs, moss cushions, broken ends
    logs_v = []
    LA, MA = Acc(), Acc()
    for i, lg in enumerate(st["logs"]):
        a = np.array(fc.to_view(lg["ax"], lg["az"], vp))
        b = np.array(fc.to_view(lg["bx"], lg["bz"], vp))
        logs_v.append((a, b, lg["r"]))
        _log(LA, MA, a, b, lg["r"], gh, 300 + i)
    for p, x, y in props:
        if p["kind"] == "stump":
            _stump(LA, MA, x, y, 0.2 + 0.06 * p["variant"], p["size"] * 1.1, gh)
    if LA.V:
        LA.build("logs", coll, [T["log"], T["stumpwood"], T["log_end"]])
    if MA.V:
        MA.build("log_moss", coll, [T["log_moss"]])

    # prototypes
    C_SHRUB = ck.source_collection("src_shrub")
    for i, (h, red) in enumerate([(0.22, 0.0), (0.28, 0.015), (0.17, 0.0), (0.25, 0.04), (0.20, 0.0)]):
        bilberry(10 + i, h, [T["stem_g"], T["leaf_a"], T["leaf_b"], T["leaf_r"]], red, C_SHRUB).name = f"a{i:02d}_bil"
    for i, h in enumerate([0.09, 0.12]):
        lingonberry(30 + i, h, [T["stem_g"], T["lingon"]], C_SHRUB).name = f"a{5 + i:02d}_lin"
    for i, h in enumerate([0.22, 0.30, 0.38] if lk.get("r4") else [0.16, 0.22, 0.28]):
        heather(35 + i, h, [T["heath_stem"], T["heath_leaf"]], C_SHRUB).name = f"a{7 + i:02d}_hea"
    C_LIC = ck.source_collection("src_lichen")
    for i in range(4 if lk.get("lichen") else 0):
        lichen_cushion(80 + i, T["lichen"], C_LIC).name = f"k{i:02d}"
    C_GRASS = ck.source_collection("src_grass")
    for i in range(3):
        grass_tuft(40 + i, C_GRASS, T["grass"]).name = f"g{i:02d}"
    C_CONE = ck.source_collection("src_cone")
    for i in range(3):
        cone_proto(50 + i, C_CONE, T["cone"], lk["cone_k"], lk.get("cone_r", 1.0)).name = f"c{i:02d}"
    C_LEAF = ck.source_collection("src_leaf")
    for i, mk in enumerate(lk.get("leaf_mats", ["birch_y", "birch_o", "birch_b", "birch_y", "birch_o"])):
        birch_leaf(60 + i, T[mk], C_LEAF).name = f"l{i:02d}"
    C_NEED = ck.source_collection("src_needles")
    for i in range(3):
        needle_mat(70 + i, [T["needle"], T["needle_old"]], C_NEED).name = f"n{i:02d}"
    C_TWIG = ck.source_collection("src_twig")
    for i in range(5):
        floor_twig(90 + i, T["floor_twig"], C_TWIG).name = f"t{i:02d}"

    # where finds sit (camera-side trunk feet, look_test.anchor_points): kept clear so a find is never buried [p]
    feet = []
    stumps_v = [(x, y, 0.2 + 0.06 * p["variant"]) for p, x, y in props if p["kind"] == "stump"] if lk.get("stump_clear") else []
    for x, y, r in game_v:
        dx, dy = CAM_XY[0] - x, CAM_XY[1] - y
        n = math.hypot(dx, dy) or 1.0
        feet.append((x + (r * 1.4 + 0.12) * dx / n, y + (r * 1.4 + 0.12) * dy / n))

    def clear(x, y, pad, logpad=None):
        ok = np.ones(len(x), bool)
        if not len(x):
            return ok
        for tx, ty, tr in zip(TX, TY, TR):
            if tx - 3 < x.max() and tx + 3 > x.min():
                ok &= (x - tx) ** 2 + (y - ty) ** 2 > (tr * 1.5 + pad) ** 2
        for a, b, r in logs_v:
            d = b - a
            t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
            ok &= (x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 > (r * 0.9 + (pad if logpad is None else logpad)) ** 2
        for fx, fy in feet:
            ok &= (x - fx) ** 2 + (y - fy) ** 2 > 0.16 ** 2
        for sx_, sy_, sr_ in stumps_v:   # birch r3 (critic: a grass wig on the stump): nothing grows on stumps [p]
            ok &= (x - sx_) ** 2 + (y - sy_) ** 2 > (sr_ * 1.3 + pad) ** 2
        return ok

    def place(name, P, src, sink, scl_rng, seed, tilt=0.12, var=None):
        r = np.random.RandomState(seed)
        n = len(P)
        if not n:
            return
        z = gh(P[:, 0], P[:, 1]) - sink
        eul = np.stack([r.uniform(-tilt, tilt, n), r.uniform(-tilt, tilt, n), r.uniform(0, 6.28, n)], 1)
        v = var if var is not None else r.randint(0, len(src.objects), n)
        ck.instances(name, np.c_[P, z], eul, r.uniform(*scl_rng, n), v, src, coll)
        log("CHECK scatter", name, n)

    def shrub_prob(x, y):
        n = NZ[5](x / 2.4, y / 2.4) + 0.35 * NZ[6](x / 0.8, y / 0.8) + (0.22 * NZ[13](x / 0.25, y / 0.25) if lk.get("r4") else 0)
        p = np.clip((n - lk["shrub_cut"]) / 0.22, 0, 1)
        p = p * p * (3 - 2 * p) * 0.97 * (1 - lk["duff_shrub"] * duff_at(x, y, lk))
        return p * (y > 0.8) * (y < 34) * clear(x, y, 0.05)
    Psh = np.concatenate([jitter_grid(0.8, 9.0, 0.07, shrub_prob, 1), jitter_grid(9.0, 34, 0.11, shrub_prob, 11)])
    zn = NZ[8](Psh[:, 0] / 2.0, Psh[:, 1] / 2.0)
    ii = np.arange(len(Psh))
    mixh = np.random.RandomState(12).random_sample(len(Psh)) < lk.get("heather_mix", 0.12)   # heather sprigs mixed in [p]
    var = np.where((zn > lk["heather"]) | mixh, 7 + ii % 3, np.where(zn < lk["lingon"], 5 + ii % 2, ii % 5))
    place("shrubs", Psh, C_SHRUB, 0.02, (0.6, 1.4) if lk.get("r4") else (0.8, 1.25), 2, tilt=0.15, var=var)
    if lk.get("lichen"):     # r4: Cladonia on the open, higher ground between the shrubs, ~10 % [p]
        def lic_p(x, y):
            o = np.clip((NZ[14](x / 1.6, y / 1.6) - 0.15) / 0.2, 0, 1) * (1 - shrub_prob(x, y)) * np.clip(relief(x, y) * 2 + 0.2, 0, 1)
            return np.clip(lk["lichen"] * 9 * o, 0, 0.95) * (y < 24) * clear(x, y, 0.05)
        place("lichen", jitter_grid(0.8, 24, 0.06, lic_p, 17), C_LIC, 0.01, (0.45, 0.85) if lk.get("r5") else (0.7, 1.4), 18, tilt=0.1)
    if lk.get("r4"):   # r4: clustered tufts, not an even net [p]
        Pgr = jitter_grid(1.2, 30, lk.get("grass_grid", 0.16), lambda x, y: lk["grass"] * np.clip((NZ[9](x / 1.2, y / 1.2) - lk.get("grass_cut", 0.25)) * 4, 0, 1) * clear(x, y, 0.1), 3)
    else:
        Pgr = jitter_grid(1.2, 30, 0.34, lambda x, y: lk["grass"] * np.clip(NZ[9](x / 2.5, y / 2.5) * 2 + 0.3, 0, 1) * clear(x, y, 0.1), 3)
    place("grass", Pgr, C_GRASS, 0.02, lk.get("grass_scale", (0.7, 1.2)), 4, tilt=0.1)
    pines = [(x, y) for k, x, y, r, s in allt if SPECIES[k]["kind"] != "broad"] or [(99.0, 99.0)]

    def cone_p(x, y):
        dmin = np.full(len(x), 1e9)
        for a, b in pines:
            dmin = np.minimum(dmin, (x - a) ** 2 + (y - b) ** 2)
        return (lk.get("cone_base", 0.06) + 0.4 * np.clip(1 - dmin / lk.get("cone_near", 9.0), 0, 1)) * clear(x, y, 0.02)
    place("cones", jitter_grid(1.0, 22, 0.45, cone_p, 7), C_CONE, -0.004, (0.85, 1.2), 8, tilt=0.2)
    def leaf_p(x, y):
        if not lk.get("leaf_clump"):
            return lk["leaf_p"] * clear(x, y, 0.0)
        hol = np.clip(0.55 - relief(x, y), 0, 1)       # birch r2: in hollows and against stems, few on moss tops [p]
        stem = np.zeros(len(x))
        for tx, ty, tr in zip(TX, TY, TR):
            if tx - 2 < x.max() and tx + 2 > x.min():
                stem = np.maximum(stem, np.exp(-np.maximum(np.hypot(x - tx, y - ty) - tr, 0) / 0.5))
        cl = np.clip((NZ[10](x / 0.9, y / 0.9) + 0.1) * 2.2, 0, 1)
        return np.clip(lk["leaf_p"] * (0.2 + 0.8 * np.maximum(hol * cl, stem)), 0, 1) * clear(x, y, 0.0)
    place("birch_leaves", jitter_grid(1.4, 24, lk.get("leaf_grid", 0.4), leaf_p, 9), C_LEAF, lk.get("leaf_sink", -0.006), lk.get("leaf_scale", (0.85, 1.15)), 10, tilt=0.35)
    place("floor_twigs", jitter_grid(0.8, 20, 0.33, lambda x, y: 0.4 * clear(x, y, 0.02, 0.0), 13), C_TWIG, lk.get("twig_sink", 0.002), (0.8, 1.3), 14, tilt=0.05)
    if lk["needle_p"]:
        def needle_p(x, y):
            pl = np.zeros(len(x))
            for px, py, pr in piles:
                pl = np.maximum(pl, np.exp(-((x - px) ** 2 + (y - py) ** 2) / pr ** 2))
            return np.clip(0.2 + lk["needle_p"] * np.maximum(duff_at(x, y, lk), pl), 0, 1) * clear(x, y, 0.0, 0.0)
        ng, ny = lk.get("needle_grid", (0.11, 12.0))
        place("needles", jitter_grid(0.6, ny, ng, needle_p, 15), C_NEED, 0.004, (0.8, 1.2), 16, tilt=0.06)

    # the game's other props at their places
    for p, x, y in props:
        z0 = float(gh(np.array([x]), np.array([y]))[0])
        k = p["kind"]
        if k == "stone":
            V, F = ellipsoid(16, 9)
            nz = fl.Noise2(p["id"])
            V = V * [p["size"] * 1.3, p["size"], p["size"] * 0.6] * (1 + 0.18 * nz(V[:, 0] * 3, V[:, 1] * 3 + V[:, 2]))[:, None]
            s = Acc()
            s.add(V + [x, y, z0 - p["size"] * 0.25], F, 0)
            s.build("stone_%d" % p["id"], coll, [T["stone"]])
        elif k in ("grass", "shrub"):
            src = C_GRASS if k == "grass" else C_SHRUB
            v = p["variant"] % 3 if k == "grass" else 7 + p["variant"] % 3
            sc_ = p["size"] / (0.22 if k == "grass" else 0.22)
            ck.instances("prop_%d" % p["id"], np.array([[x, y, z0 - 0.02]]), np.array([[0, 0, p["id"] * 1.7]]),
                         np.array([sc_]), np.array([v]), src, coll)
        elif k == "sapling":
            _sapling(coll, T, x, y, z0, max(p["size"], 0.5), p["id"])
    sc = bpy.context.scene
    day_light(*lk.get("fog", (0.010, "#E8EEEC")), sun=lk.get("sun"), fill_k=lk.get("fill_k", 0.35), world=lk.get("world"), far=lk.get("fog_far", 0.0))
    if lk.get("exposure"):
        sc.view_settings.exposure = lk["exposure"]
    log("CHECK stand %s view %d (pano look, ground %s): %d game trees, %d fill, %d logs, %d props, %d mounds, %d piles" % (
        layout["stand"], view, layout["ground"], len(game_v), len(fills), len(st["logs"]), len(props), len(mounds), len(piles)))
    return dict(camera=cam, target=target, ground_h=gh, vp=vp, game_v=game_v, coll=coll, scene=sc)


def _log(LA, MA, a, b, r, gh, seed):
    """crisp_forest_pano.build_branch at log size: a tube seated 40 % of its radius into the LOWEST ground under its
    width, bridging small hollows, radius wobble, broken side stubs, peeled-wood and moss attributes, recessed
    broken ends of decayed wood, and raised moss cushions along the top (pano collar shape) [p]."""
    rs = random.Random(seed)
    nz, nz2 = fl.Noise2(seed), fl.Noise2(seed + 1)
    Lg = float(np.linalg.norm(b - a))
    n, sides = max(20, int(Lg / 0.03)), 56          # r2: finer, for the raised moss strip and recessed wood
    t = np.linspace(0, 1, n)
    dxy = (b - a) / (Lg + 1e-9)
    perp = np.array([-dxy[1], dxy[0]])
    P = a[None] + (b - a)[None] * t[:, None]
    R = r * (1 + 0.05 * nz(t * Lg / 0.4, 0.3)) * (1 - 0.15 * t)
    zg = np.min([gh(P[:, 0] + perp[0] * k * r, P[:, 1] + perp[1] * k * r) for k in (-0.8, 0.0, 0.8)], 0)
    z = zg + R * _LK.get("log_up", 0.6)      # r5: lower (critic: the near log filled the bottom 25 %) [p]
    Z = np.maximum.accumulate(z[::-1])[::-1] * 0.25 + z * 0.75
    pts = np.c_[P, Z]
    V, F = tube(pts, R, sides)
    Vr = V.reshape(n, sides, 3)
    off = Vr - pts[:, None, :]
    up = off[..., 2] / (R[:, None] + 1e-9)
    s = (t * Lg)[:, None] * np.ones((1, sides))
    u_ = np.linspace(0, 2 * math.pi, sides, endpoint=False)[None] * r
    if _LK.get("r5"):   # r5: the around-coordinate's wrap (photo squeezed into one face strip = the grey band) sits
        # straight under the log, buried, instead of on its camera side
        u_ = (np.arctan2(off @ np.r_[perp, 0.0], off[..., 2]) + math.pi) * r
    wood = np.clip((nz(s / 0.6 + 40, u_ / 0.35) - (0.46 if _LK.get("r5") else 0.38)) / 0.1, 0, 1) * (up > -0.3) * (up < 0.55)   # r2: rarer, on the sides
    if _LK.get("r4"):   # r4 (critics: a smooth green blanket): broken moss patches on top, bark showing between [p]
        mossy = np.clip((nz2(s / 0.25 + 20, u_ / 0.12) * 0.5 + up * 1.4 - (1.22 if _LK.get("r5") else 1.05)) / 0.3, 0, 1) * (1 - wood)   # a ragged crest (r5 narrower)
    else:
        mossy = np.clip((nz2(s / 0.7 + 20, u_ / 0.4) * 0.6 + up * 1.1 - 0.35) / 0.25, 0, 1) * (1 - wood)  # r2: a strip on top
    kk = 1 + 0.03 * nz(s / 0.08, u_ / 0.05) - min(0.04, 0.25 * r) / r * wood \
        + (0.018 + 0.01 * nz2(s / 0.03, u_ / 0.03)) / r * np.clip((mossy - 0.4) / 0.3, 0, 1)
    Vr = pts[:, None, :] + off * kk[..., None]
    LA.add(Vr.reshape(-1, 3), F, 0, tid=0.4, wood=wood.ravel(), mossy=mossy.ravel(), sl=s.ravel(),
           ul=(u_ * np.ones((n, 1))).ravel())
    for e, sign in ((0, -1), (n - 1, 1)):     # recessed, jagged broken ends
        d3 = np.r_[dxy * sign, 0.0]
        jag = 0.03 + 0.06 * np.abs(fl.Noise2(seed + 7 + e)(np.linspace(0, 6, sides), 0.5))
        ring = Vr[e] + d3[None] * jag[:, None]
        cen = pts[e] - d3 * 0.02
        rings = [Vr[e], ring, cen + (ring - cen) * 0.5, cen + (ring - cen) * 0.05]
        ang = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        er = np.concatenate([np.full(sides, R[e]), np.full(sides, R[e] * 0.97), np.full(sides, R[e] * 0.5), np.full(sides, R[e] * 0.05)])
        LA.add(np.concatenate(rings), fl.grid_faces(4, sides, True), 2, er=er, ca=np.tile(np.cos(ang), 4), sa=np.tile(np.sin(ang), 4))
    for k in range(2, n - 2, max(3, n // 6)):     # broken side stubs (pano build_branch)
        if rs.random() < 0.45:
            continue
        ang = rs.uniform(-0.3, math.pi + 0.3)
        dd = np.r_[perp * math.cos(ang), math.sin(ang)] + np.r_[dxy, 0] * rs.uniform(-0.4, 0.4)
        dd /= np.linalg.norm(dd)
        q = pts[k] + dd * R[k] * 0.8
        ln = rs.uniform(0.06, 0.3)
        V, F = tube([q, q + dd * ln * 0.5, q + dd * ln], [R[k] * 0.22, R[k] * 0.16, R[k] * 0.1], 6)
        LA.add(V, F, 0, tid=0.4, wood=0.0, mossy=0.2,     # r5: real bark coordinates (no attrs = one flat photo pixel)
               sl=np.repeat([0.0, ln * 0.5, ln], 6) + k * 0.37, ul=np.tile(np.arange(6) / 6 * 2 * math.pi * R[k] * 0.22, 3))
    a_ = np.linspace(0, np.pi, 6)
    for k in range(0):                           # r2: pebble cushions dropped (critic); the moss strip is in the tube
        ti = rs.uniform(0.04, 0.96)
        i = min(int(ti * (n - 1)), n - 1)
        if mossy[i].max() < 0.4:
            continue
        ang = rs.gauss(math.pi / 2, 0.55)
        c = pts[i] + np.r_[perp * math.cos(ang), math.sin(ang)] * R[i] * 0.97
        wid, hgt = rs.uniform(0.03, 0.08), rs.uniform(0.012, 0.035)
        ph = rs.uniform(0, 6.28)

        def warp(X, Y, Z, th, rad, z, ph=ph):
            k_ = 1 + 0.14 * np.sin(3 * th + ph) + 0.07 * np.sin(5 * th + 2 * ph)
            return X * k_, Y * k_, Z
        V, F = lathe(np.sin(a_), -np.cos(a_), 10, warp)
        V = V * np.array([wid, wid * 0.8, hgt]) + c - np.array([0, 0, hgt * 0.4])
        MA.add(V, F, 0, relief=0.55, litter=0.0, contact=0.0)


def _stump(LA, MA, sx, sy, sr, hgt, gh):
    """crisp_forest_pano.build_stump, scaled to the game prop's height (pano: 0.5 m): flared, wavy, moss cap [p]."""
    z0 = float(gh(np.array([sx]), np.array([sy]))[0])
    k_ = hgt / 0.5
    zl = np.linspace(-0.3, 0.42, 10) * k_
    zz = np.concatenate([zl, np.array([0.47, 0.5, 0.505]) * k_])
    rr = np.concatenate([sr * (1 + 0.5 * np.exp(-np.maximum(zl, 0) / 0.12)), [sr * 0.85, sr * 0.45, 0.01]])

    def warp(X, Y, Z, th, r, z):
        k = 1 + 0.08 * np.sin(5 * th) + 0.05 * np.sin(11 * th + 1)
        top = (z > 0.44 * k_)
        return sx + X * k, sy + Y * k, z0 + Z + top * (0.05 * np.sin(3 * th) + 0.03 * np.cos(7 * th))
    V, F = lathe(rr, zz, 28, warp)
    ex = {}
    if _LK.get("r5"):   # r5: bark coordinates on the stump sides (none = one flat photo pixel); the wrap faces away
        th0 = math.atan2(sy - CAM_XY[1], sx - CAM_XY[0])
        th = np.linspace(0, 2 * np.pi, 28, endpoint=False)
        ex = dict(ul=np.tile(np.mod(th - th0, 2 * np.pi) * sr, len(zz)), sl=np.repeat(zz, 28))
    LA.add(V, F, 1 if _LK.get("stump_grey") else 0, tid=0.6, wood=np.r_[np.zeros(10 * 28), np.ones(3 * 28)], mossy=0.0, **ex)   # birch r2: weathered grey-brown wood, no white bark [p]
    rd = np.array([0.0, 0.45, 0.8, 0.98, 1.06, 1.09, 1.08, 1.06]) * sr
    zd = np.array([0.535, 0.55, 0.535, 0.515, 0.49, 0.45, 0.40, 0.36]) * k_

    def dwarp(X, Y, Z, th, r, z):
        k = 1 + 0.08 * np.sin(5 * th) + 0.05 * np.sin(11 * th + 1)
        top = (z > 0.44 * k_) * (0.05 * np.sin(3 * th) + 0.03 * np.cos(7 * th))
        hem = (0.05 * (0.5 + 0.5 * np.sin(3 * th + 1.3)) + 0.035 * (0.5 + 0.5 * np.sin(7 * th + 0.4))) * np.clip((0.47 * k_ - z) / (0.11 * k_), 0, 1)
        return sx + X * k, sy + Y * k, z0 + Z + top - hem
    V, F = lathe(rd, zd, 36, dwarp)
    MA.add(V, F, 0, relief=0.45, litter=0.0, contact=0.0)


def _sapling(coll, T, x, y, z0, h, seed):
    """A young pine for the game's sapling prop: a stem and 4-5 whorls of short branches ending in needle clumps [p]."""
    r = random.Random(seed)
    W, N = Acc(), Acc()
    V, F = tube([[x, y, z0 - 0.03], [x + r.uniform(-.02, .02), y, z0 + h * 0.5], [x, y + r.uniform(-.02, .02), z0 + h]], [0.012, 0.008, 0.002], 6)
    zs_ = 0.0 if _LK.get("r4") else 5.0                     # r4: grey-brown young stem, not an orange line [p]
    W.add(V, F, 0, tid=0.5, hz=np.full(len(V), 0.6 * (zs_ > 0)), zl=np.full(len(V), zs_))
    bV, bF = ellipsoid(8, 5)
    for wi in range(r.randint(4, 5)):
        z = h * (0.25 + 0.7 * wi / 4.5)
        for k in range(r.randint(3, 5)):
            a = r.uniform(0, 6.28)
            L = 0.35 * h * (1.05 - z / h) + 0.05
            q0 = np.array([x, y, z0 + z])
            q1 = q0 + np.array([math.cos(a) * L, math.sin(a) * L, 0.25 * L])
            V, F = tube([q0, (q0 + q1) / 2, q1], [0.004, 0.003, 0.0015], 4)
            W.add(V, F, 0, tid=0.5, hz=np.full(len(V), 0.6 * (zs_ > 0)), zl=np.full(len(V), zs_))
            s3 = np.array([0.07, 0.07, 0.045]) * (0.6 + L) * (1.5 if _LK.get("r4") else 1.0)
            if _LK.get("sap_leaf"):   # birch r2 (critics: a bare stick): a young birch, small leaves along the twig [p]
                for j in range(r.randint(*_LK.get("sap_leaves", (12, 18)))):
                    lf, lF = leaf_mesh(1.0, 0.72, cup=0.3, bend=-0.1, segs=8, rings=5)
                    a1, a2 = r.uniform(0, 6.28), r.uniform(-1.2, 0.4)
                    Rz = np.array([[math.cos(a1), -math.sin(a1), 0], [math.sin(a1), math.cos(a1), 0], [0, 0, 1]])
                    Ry = np.array([[math.cos(a2), 0, math.sin(a2)], [0, 1, 0], [-math.sin(a2), 0, math.cos(a2)]])
                    q = q0 + (q1 - q0) * r.uniform(0.3, 1.0) + np.array([0, 0, -0.01])
                    N.add((lf * r.uniform(*_LK.get("sap_leaf_s", (0.035, 0.055)))) @ (Rz @ Ry).T + q, lF, 0)
            elif _LK.get("r5"):   # r5 (critics: coin / ball clumps): needle tufts along and at the end of the branch [p]
                for q in (q0 + (q1 - q0) * 0.55, q1):
                    for j in range(16):
                        dn = np.array([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.3, 1.0)])
                        dn /= np.linalg.norm(dn) + 1e-9
                        V, F = tube([q, q + dn * r.uniform(0.025, 0.045)], [0.0012, 0.0005], 3)
                        N.add(V, F, 0)
            else:
                N.add(bV * s3 + q1, bF, 0)
    if not _LK.get("r5"):
        N.add(bV * np.array([0.05, 0.05, 0.09]) + [x, y, z0 + h], bF, 0)
    W.build("sapling_wood_%d" % seed, coll, [T["birch_bark" if _LK.get("sap_leaf") else "pine_bark"]])
    N.build("sapling_needles_%d" % seed, coll, [T["leaf_b" if _LK.get("sap_leaf") else "sapling"]])


def day_light(fog_d=0.010, fog_col="#E8EEEC", sun=None, fill_k=0.35, world=None, far=0.0):
    """crisp_forest_pano set_look('day'): SUN 4.6 warm from the upper left a little in front (1.2 deg), FILL 0.35 cool
    without shadow, world #B9C9C0 0.78, fog box 0.010 with a 9 m scale height, none in the near 2.5 m, colour #E8EEEC,
    anisotropy 0.45."""
    sd, se, scol = sun or ((-0.65, -0.25, 0.72), 4.6, (1.0, 0.93, 0.80))
    fl.sun("SUN", sd, se, scol, 1.2)
    fl.sun("FILL", (0.5, 0.6, 0.6), fill_k, _LK.get("fill_col", (0.80, 0.90, 1.0)), 20, shadow=False)   # birch r2: green bounce [p]
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hexc((world or ("#B9C9C0",))[0])
    bg.inputs["Strength"].default_value = (world or (0, 0.78))[1]
    fogbox(fog_d, _LK.get("fog_hs", 9.0), 2.5, fog_col, 0.45, far)


def fogbox(d0, hs, near, col, aniso, far=0.0):
    """The pano fog box, built on a CLEARED node tree with a fresh output node: in Blender 5.2 a kept default output
    node can turn stale after the other nodes are removed (round 1 re-render, 30 Oct: it showed one 'Vector' input,
    the fog was skipped, and the empty box surface rendered black, hiding the sky and the sun). If the Volume socket
    is still missing the box is hidden, so a fog failure can never black out the frame."""
    m = bpy.data.materials.new("fog")
    m.use_nodes = True
    fn = m.node_tree
    fn.nodes.clear()
    out = fn.nodes.new("ShaderNodeOutputMaterial")
    geo = fn.nodes.new("ShaderNodeNewGeometry")
    sepz = fn.nodes.new("ShaderNodeSeparateXYZ")
    fn.links.new(geo.outputs["Position"], sepz.inputs[0])
    dvm = fn.nodes.new("ShaderNodeVectorMath")
    dvm.operation = "DISTANCE"
    fn.links.new(geo.outputs["Position"], dvm.inputs[0])
    dvm.inputs[1].default_value = tuple(bpy.context.scene.camera.location)
    nr = ramp01(fn, dvm.outputs["Value"], near, near + 6.0)
    dz = _m(fn, "EXPONENT", _m(fn, "MULTIPLY", _m(fn, "DIVIDE", sepz.outputs["Z"], hs), -1.0))
    vol = fn.nodes.new("ShaderNodeVolumePrincipled")
    dens = _m(fn, "MULTIPLY", _m(fn, "MULTIPLY", dz, d0), nr)
    if far:   # r4: a far haze from 30 m that swallows the far trunks and the horizon line, keeps the mid ground clear [p]
        dens = _m(fn, "MULTIPLY_ADD", ramp01(fn, dvm.outputs["Value"], *_LK.get("far_r", (30.0, 90.0))), _m(fn, "MULTIPLY", dz, far), dens)
    fn.links.new(dens, vol.inputs["Density"])
    vol.inputs["Color"].default_value = hexc(col)
    vol.inputs["Anisotropy"].default_value = aniso
    me = bpy.data.meshes.new("fogbox")
    fv = [[x, y, z] for z in (-3, 45) for y in (-80, 140) for x in (-110, 110)]
    me.from_pydata(fv, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(m)
    ob = bpy.data.objects.new("fogbox", me)
    bpy.context.scene.collection.objects.link(ob)
    vin = out.inputs.get("Volume")
    if vin is None:
        ob.hide_render = True
        log("WARN fog: no Volume socket (%s); fog box hidden" % [s.name for s in out.inputs])
    else:
        fn.links.new(vol.outputs[0], vin)
        log("CHECK fog box d0 %.3f hs %.1f near %.1f" % (d0, hs, near))
    return ob
