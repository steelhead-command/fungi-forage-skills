"""Species presets every real species of a body shape inherits through plan.py (pure Python: plan.py runs without bpy).

Drawing and game-look choices [p], never fungus facts; the facts they follow are cited. The golden M1 rebuild
(build.py --golden) never reads these, so it stays exact.

FUNNEL (golden chanterelle, 29 Oct 2026; Luke's corrections + critic round 1):
  params  n 12: ~3x fewer, thicker false gills than M1 (spacing still unsourced)
          bend / bend_dir_deg / taper / irreg / stem_rows: Luke "The stem is not straight: slightly curved and off-axis,
          irregular, tapering downwards (S10, S7)"
  look    straight_inner, fork_start 0.6: S5 "straight near to the stem but forked and more sinuous towards the edge"
          valley_k 0.15, under_mask_mid: S9 "uniformly coloured" hymenium
          stem_dent_k 0.2: S10 "Surface smooth"
          decurrent_fade [lo, hi]: ridges run on down the stem and fade out over lo..hi of the stem length, each ridge
            its own length (staggered ends), Luke + S5 "decurrent, extending well down the stem"
          join_blend: the top of the stem blends into the hymenium colour over this fraction of the stem (S6 "merging
            into the cap"), so no hard line
          weld_normals: stem and underside share smooth normals at the join (one continuous surface)
          soil: a little soil on the lowest fraction of the stem and the foot (Luke)
          top_dent_k 0.5: half the M1 thumbprint dents on the cap top (critics: hammered / smeared noise)
          top_rough 0.8, top_sheen 0.15, top_spec 0.25: matte, finely velvety cap (S12 "finely velutinous"), stills only
  round 2 (critics, 29 Oct): stem_mask_mid [0.3, 0.55] and under_mask_mid [0.5, 0.85] hold stem + foot near the cap's golden mid-tone (Luke L2, S6
          "same colour as or somewhat paler than the cap"); join_max 1.0 (no 15% colour step at the join); cross_veins
          0.75 (S9 "forked veins that later join up") in the outer third; ridge_taper 0.4 (ridges shallower toward the
          stem); fibre_k (fine fibres along cap and stem); specks (soil specks on the lower 45% of the stem)
"""
FUNNEL = {
    "params": {"n": 12, "bend": 0.06, "bend_dir_deg": 10.0, "taper": 0.2, "irreg": 0.05, "stem_rows": 3},
    "look": {"straight_inner": True, "fork_start": 0.6, "valley_k": 0.15, "under_mask_mid": [0.5, 0.85],
             "stem_dent_k": 0.2, "top_rough": 0.8, "top_sheen": 0.3, "top_spec": 0.35,
             "decurrent_fade": [0.2, 0.45], "join_blend": 0.35, "weld_normals": True, "soil": 0.22, "top_dent_k": 0.5,
             "stem_mask_mid": [0.3, 0.55], "join_max": 1.0, "cross_veins": 0.75, "ridge_taper": 0.4, "fibre_k": 1.0,
             "specks": 0.45, "top_spec": 0.25, "top_sheen": 0.15,
             "note": "funnel species preset (presets.FUNNEL) [p]: critic round 1 + Luke's corrections, 29 Oct 2026"},
}
# GILLED (button mushroom, 29 Oct 2026): grown from FUNNEL. Luke's chanterelle corrections apply to every species:
#   stem not ruler-straight (bend / irreg / taper), no hard seam where the underside meets the stem (weld_normals, and
#   gap_blend: the free-gill groove takes the stem colour and blends into the gills), matte cap (top_rough, low sheen and
#   specular), a little soil at the foot, colours from the profile's photo-sampled hexes (plan.py). Gilled-only:
#   lamellulae in tiers (gill_tiers), soft inner gill ends (gill_end_soft), paler gill edges (edge_pale), cap scales
#   fading to the margin (scales_k; only species whose profile names scales should keep it) and stem flakes below the
#   ring (flakes_k; same). Gill counts stay drawing choices until a spacing per cm is sourced.
GILLED = {
    "params": {"n": 22, "bend": 0.06, "bend_dir_deg": 20.0, "taper": 0.06, "irreg": 0.04, "wav": 0.25, "incurve": 0.5,
               "pole_fix": True},   # round 1: tiny pole rings, no texture starburst at cap apex / foot
    "look": {"weld_normals": True, "gap_blend": True, "pole_fade": [0.1, 0.5], "under_still_pitch": -30, "gill_tiers": 3, "gill_pow": 3, "gill_wob": 0.12,
             "gill_end_soft": 0.05, "edge_pale": 0.25, "valley_k": 0.25, "under_mask_mid": [0.35, 0.7],
             "stem_mask_mid": [0.0, 0.35], "stem_dent_k": 0.15, "top_dent_k": 0.25, "top_rough": 0.75,
             "top_sheen": 0.1, "top_spec": 0.3, "soil": 0.12, "specks": 0.3, "fibre_k": 0.8,
             "note": "gilled species preset (presets.GILLED) [p]: Luke's chanterelle corrections + button mushroom, 29 Oct 2026"},
}
# INKCAP (shaggy ink cap, 29 Oct 2026): grown from FUNNEL + GILLED. Luke's chanterelle corrections apply to every
#   species: stem not ruler-straight (bend / irreg, slight apex taper, swollen base), no hard seam where the gills meet the
#   stem (weld_normals, gap_blend: the free-gill groove at the inner apex takes the stem colour), matte cap (top_rough,
#   low sheen / specular), a little soil at the foot, colours from the profile's photo-sampled hexes (plan.py).
#   Inkcap-only: young closed egg-shaped cap (open 0.15, egg) as the default stage; shaggy recurved scales in staggered
#   rows (shag_cm, shag_*; S1/S6/S10 words, sizes [p]) with an unbroken pale-brown skin at the apex (disc_k,
#   shag_apex_cm); silhouette lumps (shag); a loose ring low on the stem when the profile names one (ring_h low:
#   S5 "movable and often falls down to the base"). Gill counts stay drawing choices until a spacing per cm is sourced.
INKCAP = {
    "params": {"n": 30, "bend": 0.03, "bend_dir_deg": 25.0, "irreg": 0.035, "apex_taper": 0.12, "bulb": 1.2,
               "open": 0.15, "egg": 0.14, "top_p": 2.9, "shag": 0.05, "wav": 0.2, "pole_fix": True, "hug": 0.6,
               "ring_h": 0.22, "ring_w": 0.10, "ring_drop": 0.015, "ring_t": 0.008, "ring_rag": 0.5},
    "look": {"weld_normals": True, "gap_blend": True, "under_still_pitch": -30, "gill_tiers": 3, "gill_pow": 3,
             "gill_wob": 0.12, "gill_end_soft": 0.03, "edge_pale": 0.2, "valley_k": 0.1, "under_mask_mid": [0.0, 0.25],
             "stem_mask_mid": [0.0, 0.12], "stem_dent_k": 0.05, "top_dent_k": 0.15, "top_rough": 0.85,
             "top_sheen": 0.1, "top_spec": 0.25, "soil": 0.02, "soil_foot": 0.05, "pole_fade": [0.1, 0.5], "specks": 0,
             "fibre_k": 0.25, "photo_pole_fade": True, "v_weight": [0.5, 0.8, 3.0, 0.5],
             "shag_cm": 0.9, "shag_jit": [0.55, 0.6], "shag_w": 0.85, "shag_apex_cm": 0.8, "shag_h": 0.02, "shag_bg": 0.05, "shag_tip_k": 0.9,
             "shag_crev_k": 0.12, "shag_brown_frac": 0.4, "disc_k": 1.0, "shag_rag": 0.35, "shag_gap": 0.12,
             "shag_scatter": True, "shag_sizes": [1.2, 0.75, 0.4], "shag_bands": [0.35, 0.65], "shag_hmul": [1.0, 0.7, 0.4],
             "shag_rot": 25.0, "shag_wool": [0.25, 9.0], "disc_frac": 0.2,
             "top_mask_mid": [0.0, 1.0], "stem_fibre": [0.0, 0.0], "hero_grass": 420, "hero_turf": 1600, "hero_leaves": 60,
             "hero_far": 900, "hero_bg": ["#3A5A1E", "#9DBA5A"], "hero_expo": 0.25,
             "shag_disp_cm": 0.18, "disc_hold": 0.45, "shag_tip_all": 0.25, "top_val_noise": [0.1, 1.5], "top_rough_var": 0.12,
             "note": "inkcap species preset (presets.INKCAP) [p]: Luke's chanterelle corrections + shaggy ink cap, 29 Oct 2026; critic fix round 1 (scattered scales, brown apex, white smooth stem, off-white gills); round 2 (stills-only lifted scale relief, broader pale-brown apex zone, browner tips, cap value / roughness variation)"},
}
# ODD_FORM (dung cannon, Pilobolus crystallinus, 29 Oct 2026): grown from FUNNEL. Luke's chanterelle corrections apply to
#   every species: stem not ruler-straight (bend / irreg, slight taper), no hard seam where the head meets the stem
#   (weld_normals: one smooth surface; join_blend off because an odd form's head is a different tissue, e.g. a black
#   capsule on a clear vesicle), matte not waxy (top_rough, low sheen / specular), colours from the profile's photo-
#   sampled hexes (plan.py), soil only at the foot (soil_foot; dung / wood species get their own hero substrate via
#   hero_substrate). No underside relief (under_kind none). Odd-form-only look keys: stem_glass (an unpigmented,
#   clear stalk renders as a water-clear, refractive stills material: Pilobolus S2 "without pigmentation"; the game
#   tints the mask as usual), hero_substrate ("dung": a dung hero bed with fibres, hyphal fuzz and a few more
#   fruit bodies, scaled to the real size; "forest": the default forest floor), hero_cluster (extra copies) [p].
ODD_FORM = {
    "params": {"bend": 0.03, "bend_dir_deg": 30.0, "taper": 0.12, "irreg": 0.02, "stem_rows": 0, "segs": 48,
               "cap_h_over_cap": 0.7, "head_p": 2.2, "neck": 0.75, "under_drop": 0.15, "swell_peak": 0.6,
               "swell_p": 2.0, "swell_p_lo": 1.4},
    "look": {"weld_normals": True, "stem_dent_k": 0.03, "top_dent_k": 0.05, "fibre_k": 0.0, "valley_k": 0.0,
             "top_rough": 0.5, "top_sheen": 0.0, "top_spec": 0.35, "under_rough": 0.5, "soil": 0.04, "soil_foot": 0.6,
             "specks": 0, "stem_mask_mid": [0.0, 0.3], "under_mask_mid": [0.2, 0.6], "top_mask_mid": [0.2, 0.6],
             "hero_substrate": "forest",
             "note": "odd_form species preset (presets.ODD_FORM) [p]: Luke's chanterelle corrections + dung cannon, 29 Oct 2026"},
}
# OYSTER_FAN (oyster mushroom, Pleurotus ostreatus, 29 Oct 2026): grown from FUNNEL (a depressed cap whose underside
#   flares into the stem; decurrent ridges -> decurrent gills) + GILLED (gill tiers). Luke's chanterelle corrections apply
#   to every species: no hard seam where the gills meet the stem (the gills run on down the stem and fade out with
#   staggered ends: decurrent_fade; join_blend / join_max: the stem top takes the gill colour; weld_normals), stem not
#   ruler-straight (bend out to the side, taper, irreg), matte not waxy (top_rough, low sheen / specular), colours from the
#   profile's photo-sampled hexes (plan.py), a little wood debris colour at the foot (soil), never a white-stemmed
#   photo setting the stem. Oyster-only: eccentric fan / kidney cap (ecc, notch, lobes), stem out to the side
#   (bend_dir_deg 180), inrolled margin, hero_substrate "wood" (the fruit bodies grow out of a bark-covered log, not out
#   of the forest floor), hero_cluster copies along the log (oysters grow in overlapping groups). Gill counts stay
#   drawing choices until a spacing per cm is sourced.
OYSTER_FAN = {
    "params": {"n": 24, "bend": 0.1, "bend_dir_deg": 180.0, "taper": 0.18, "irreg": 0.04, "ecc": 0.7, "notch": 0.12,
               "lobes": 0.15, "lumps": 0.035, "wav": 0.6, "incurve": 0.6, "droop": 0.05, "cap_h_over_cap": 0.22, "dip": 0.09, "thick": 0.09, "pole_fix": False},
    "look": {"weld_normals": True, "decurrent_fade": [0.12, 0.35], "join_blend": 0.3, "join_max": 1.0,
             "gill_tiers": 3, "gill_pow": 3, "gill_wob": 0.1, "edge_pale": 0.15, "valley_k": 0.1, "ridge_taper": 0.3,
             "under_mask_mid": [0.0, 0.2], "stem_mask_mid": [0.0, 0.3], "top_mask_hold": [0.45, 0.95], "top_streak": [0.35, 90], "top_disc": [0.25, 0.45],
             "stem_dent_k": 0.1, "top_dent_k": 0.2, "top_rough": 0.7, "top_sheen": 0.05, "top_spec": 0.3,
             "under_rough": 0.75, "fibre_k": 0.5, "soil": 0.05, "soil_foot": 0.25, "specks": 0, "pole_fade": [0.1, 0.4],
             "photo_pole_fade": True, "under_still_pitch": -35, "hero_substrate": "wood", "hero_cluster": 2, "hero_pitch": -2, "hero_yaw": -35, "hero_trunks": 5, "pole_flat": 0.25, "hero_ground_size": 60, "hero_moss": 0.2, "hero_bg": ["#34402A", "#8C9670"],
             "note": "oyster_fan species preset (presets.OYSTER_FAN) [p]: Luke's chanterelle corrections + oyster mushroom, 29 Oct 2026"},
}
# SHELF (northern red belt, Fomitopsis mounceae, 29 Oct 2026): grown from FUNNEL (lathe profile, M1 wavy rim) and
#   OYSTER_FAN (outline warped off the circle, lobes, lumps, wood hero). Luke's chanterelle corrections, read for a
#   bracket: no hard seam where the pore surface meets the rim or the wood (weld_normals across the rim roll; the
#   underside curves down into the wood: under_drop; margin_pale: the pore surface takes the rim colour toward the
#   margin), nothing ruler-regular (lobes, lumps, asym, droop, wav: no perfect half disc), matte except where a source
#   says varnished (zone_rough), colours from the profile's photo-sampled cap hexes laid out as concentric zones from
#   the rim (lightest) to the wood (darkest) (top_zones "by_lum", zone_rim: a held pale marginal band), hero on a real
#   standing trunk sunk in moss and litter (hero_substrate "trunk"). Thickness, rim size, hoof, zone widths [p]:
#   no source gives them (profile gaps / photos_needed).
SHELF = {
    "params": {"thick_over_cap": 0.16, "margin_over_cap": 0.05, "rim_w": 0.6, "hoof": 0.15, "under_drop": 0.035,
               "top_p": 2.2, "wav": 0.35, "lobes": 0.05, "lumps": 0.01, "droop": 0.02, "asym": 0.05, "tilt": 0.05,
               "segs": 56, "top_rows": 11, "under_rows": 7, "rim_rows": 7},
    "look": {"weld_normals": True, "top_zones": "by_lum", "zone_rim": 0.14, "zone_wob": 0.05, "zone_lines": [0.08, 26],
             "zone_rough": [0.75, 0.42, 0.7], "top_dent_k": 0.15, "fibre_k": 0.0, "valley_k": 0.0,
             "under_mask_mid": [0.0, 0.18], "under_rough": 0.85, "margin_pale": 0.86, "pole_flat": 0.12,
             "under_still_pitch": -35, "still_yaw": -35, "hero_substrate": "trunk", "hero_yaw": -70, "hero_pitch": 14,
             "hero_bg": ["#26301C", "#7C8462"],
             "note": "shelf species preset (presets.SHELF) [p]: Luke's chanterelle corrections + northern red belt, 29 Oct 2026"},
}
# BOLETE (bay bolete, Imleria badia, 30 Oct 2026): grown from FUNNEL (lathe, bent / irregular stem, weld_normals,
#   join_blend) + GILLED (rounded foot, pole_fix) + SHELF (pores: under_relief_k / under_dent_k low in the game maps, the
#   stills carry a fine object-space pore field at the sourced density, under_pore_bump, set by plan.py). Luke's
#   chanterelle corrections apply to every species: no hard seam where the pore surface meets the stem (weld_normals;
#   the stem apex blends into the pore colour, join_blend), stem not ruler-straight (bend near the base, irreg, wider
#   toward the base: club), matte not waxy (top_rough ~0.6, low sheen / specular: "kid-leather"), colours from the
#   profile's photo-sampled hexes (plan.py), stem paler at the apex and darker below (stem_grad), lengthwise stem
#   streaks (stem_streak), a little soil at the foot, hero sunk in a moss + needle forest floor (hero_sink, moss tufts
#   packed round the foot). Cap height, tube depth, sag, club and the hero set are drawing choices [p].
BOLETE = {
    "params": {"bend": 0.03, "bend_dir_deg": 25.0, "bend_pow": 2.6, "irreg": 0.035, "club": 0.25, "lumps": 0.012,
               "tilt": 0.04, "wav": 0.3, "wav_odd": 0.5, "stem_n": 6, "top_n": 6, "under_n": 5, "segs": 56},
    "look": {"weld_normals": True, "join_blend": 0.08, "join_max": 0.9, "under_mask_mid": [0.15, 0.55],
             "stem_mask_mid": [0.0, 1.0], "stem_grad": [0.15, 0.85, 1.2], "stem_streak": [0.25, 70, 0.6],
             "top_mask_mid": [0.0, 1.0], "top_mask_hold": [0.25, 0.85], "top_disc": [0.2, 0.5],
             "top_rough": 0.6, "top_rough_var": 0.12, "top_sheen": 0.05, "top_spec": 0.3, "top_dent_k": 0.12,
             "stem_dent_k": 0.08, "fibre_k": 0.6, "top_fibre": 0.25, "valley_k": 0.0, "under_relief_k": 0.05,
             "under_dent_k": 0.08, "under_pole_even": 0.3, "under_rough": 0.8, "pole_fade": [0.1, 0.4],
             "photo_pole_fade": True, "pole_flat": 0.2, "soil": 0.08, "soil_pow": 0.5, "soil_foot": 0.6,
             "specks": 0.12, "under_still_pitch": -30, "still_samples": [128, 2.0], "tex_closest": True,
             "uv_v_clamp": True, "hero_blades": 0, "hero_leaves": 0, "hero_sink": 0.08, "hero_fstop": 2.0,
             "hero_pitch": 32, "hero_grain": 0.012, "hero_needle_lean": 0.04,
             "hero_moss_shoots": [2500, 1200, 0.8, 2.2], "hero_turf": 0,
             "note": "bolete species preset (presets.BOLETE) [p]: Luke's chanterelle corrections + bay bolete, 30 Oct 2026"},
}
# TOOTH_PORED (red-juice tooth, Hydnellum peckii, 30 Oct 2026): grown from FUNNEL (a hymenium that flares out of the
#   stem and runs on down it: decurrent_fade, join_blend, weld_normals) + BOLETE (rounded foot, bend near the base,
#   apex-safe cap lumps, stills pore / velvet bumps, moss + needle forest hero with the base sunk). Luke's chanterelle
#   corrections apply to every species: no hard seam where the teeth meet the stem (the 3D spine field runs on down the
#   stem and fades out patch by patch, relief_match keeps its depth across the join, the stem top takes the hymenium
#   colour), stem not ruler-straight (bend, irreg, taper), matte not waxy (top_rough ~0.8, low sheen / specular),
#   colours from the profile's photo-sampled hexes (plan.py), hero sunk in moss and conifer duff (hero_sink). Teeth as
#   real spines in stills / hero only (lights.py teeth_mesh: plan.py sets the sourced spine length; spacing stays a
#   drawing choice until sourced); the game maps carry them as texture. Shapes, counts, heights [p].
TOOTH_PORED = {
    "params": {"bend": 0.03, "bend_dir_deg": 25.0, "bend_pow": 2.4, "irreg": 0.04, "taper": 0.12, "lobes": 0.05,
               "lumps": 0.012, "knobs": 0.006, "tilt": 0.03, "wav": 0.35, "wav_odd": 0.4},
    "look": {"weld_normals": True, "decurrent_fade": [0.25, 0.5], "relief_match": True, "join_blend": 0.3,
             "join_max": 1.0, "under_mask_mid": [0.2, 0.6], "stem_mask_mid": [0.0, 0.5], "valley_k": 0.3,
             "top_rough": 0.8, "top_rough_var": 0.12, "top_sheen": 0.1, "top_spec": 0.25, "top_dent_k": 0.35,
             "stem_dent_k": 0.1, "under_dent_k": 0.1, "under_rough": 0.85, "fibre_k": 0.3, "pole_fade": [0.1, 0.4],
             "photo_pole_fade": True, "pole_flat": 0.15, "soil": 0.3, "soil_pow": 0.5, "soil_foot": 0.8,
             "specks": 0.1, "under_still_pitch": -30, "still_samples": [128, 2.0], "tex_closest": True,
             "uv_v_clamp": True, "hero_blades": 0, "hero_leaves": 0, "hero_sink": 0.2, "hero_fstop": 2.0,
             "hero_pitch": 26, "hero_grain": 0.012, "hero_needle_lean": 0.15, "hero_moss_shoots": [2500, 1500, 0.6, 2.2],
             "hero_turf": 0,
             "note": "tooth_pored species preset (presets.TOOTH_PORED) [p]: Luke's chanterelle corrections + red-juice tooth, 30 Oct 2026"},
}
PRESETS = {"bolete": BOLETE, "funnel": FUNNEL, "tooth_pored": TOOTH_PORED, "gilled": GILLED, "inkcap": INKCAP, "odd_form": ODD_FORM, "oyster_fan": OYSTER_FAN,
           "shelf": SHELF}
