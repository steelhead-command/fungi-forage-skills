"""Kit asset: red alder (Alnus rubra), new 31 Oct 2026 for alder_creek (second gen) on the beech builder
(cascade_broadleaf.py). species.py tell (Content/trees.json): "Thin, smooth grey bark, often near-white with lichen;
catkins and cone-like seed parts through winter".
Checked against the alder_creek photos (photo-library/cascade_lowland/alder_creek: eye_level_01/02/03, floor_45_01
looked at only (CC BY / BY-SA); ground_closeup_03 CC0 = the bark texture via gen2/make_tex.py -> _tex/alder_bark_*):
straight, slim pale grey-white boles blotched with white lichen and dark speckles, often in clumps, moss up the lower
stem and in streaks higher (eye_level_01), forking high into 2-3 ascending leads under a narrow, rounded, open crown,
the leaves ovate, toothed, dark green, the edge rolled under; summer (all eye-level photos are in leaf).
Variants: A young 7 m (the game's stand trees), B 13 m (fill), C 4 m understorey, D sapling 2.2 m. The stand scales
them to the game's heights so whole crowns fit the hunt frame (MacBook eye note 31 Oct). LOD 0 / 1 / 2 [p all].
r1 (preview r0: open umbrella tiers, clean boles; photos: fuller rounded crowns, moss up the stems): dens 1.15 -> 1.9,
crowns 0.87x narrower, moss foot 0.6-2.4 m and 30 % patches [p].
  zsh run_heavy.zsh kit-red_alder kit/build_asset.py -- red_alder --samples 32"""
import kit_common as kc
import beech as B
import cascade_broadleaf as cb

VARIANTS = {   # 31 Oct leafy fix (MacBook: "the red alders read as bare dead snags; full leafy crowns, red alder leaves,
    # dense rounded crowns"): fork 0.58 -> 0.36 (crown from ~1/3 up), crowns wider, 1.5x denser limbs / sprays, leaves
    # along the leads from 20 % (was 55 %); v1 kept as Art/forest/kit/red_alder/red_alder_v1_snag.blend [p all]
    "A": dict(seed=211, H=7.0, r0=0.11, fork=0.36, leads=(2, 3), Rc=2.4, flare=0.35, dens=2.9, lean=(0.5, 3.0), lead_s0=0.2),
    "B": dict(seed=223, H=13.0, r0=0.18, fork=0.40, leads=(2, 3), Rc=3.4, flare=0.40, dens=2.6, lean=(0.5, 2.5), lead_s0=0.2),
    "C": dict(seed=227, H=4.0, r0=0.06, fork=0.34, leads=(2, 2), Rc=1.6, flare=0.30, dens=2.8, lean=(1.0, 4.0), lead_s0=0.2),
    "D": dict(seed=229, H=2.2, r0=0.022, fork=1.0, leads=(1, 1), Rc=0.9, flare=0.2, dens=1.0, lean=(1.0, 6.0), sapling=True),
}
LOD = B.LOD
MATS = B.MATS
_spray = cb.spray_maker("red_alder", cb.alder_leaf, {0: 11, 1: 8, 2: 6}, {0: (0.08, 0.11), 1: (0.095, 0.13), 2: (0.13, 0.17)},   # 31 Oct: fuller sprays [p]
                        (0.22, 0.38))


def materials(barks):
    MATS.clear()
    MATS.update(
        leaf=kc.foliage_mat("red_alder_leaf", "#3A5A22", "#6E8C3A", tip="#7E9A44", trans=0.45, rough=0.5, sss=0.12,
                            spec=0.35, shade_k=0.55, inner="#14200C", tv_col="#5E7E34", tv_k=0.35),
        twig=kc.wood_mat("red_alder_twig", "#4A4440", "#6A625A", rough=0.7),
        bark=cb.bark("red_alder_bark", "#A8A69C", "#D6D4CA", "#6E6C66", "#E2E0D6", moss=("#3E4C20", "#5E6E2C"),
                     moss_foot=(0.6, 2.4), moss_cover=0.30, photo="alder_bark", photo_k=0.7, tile=(0.32, 1.2)),
        limb=kc.wood_mat("red_alder_limb", "#8A8880", "#A6A49C", rough=0.65),
        branch=kc.wood_mat("red_alder_branch", "#5E5A54", "#78746C", rough=0.7),
    )
    return MATS


def protos(quality):
    return kc.source(f"src_red_alder_spray_q{quality}", [_spray(400 + i, quality) for i in range(4)])


def build(name, var="A", lod=0):
    return cb.build(VARIANTS, name, var, lod)


PREVIEW = cb.preview(9.0)
