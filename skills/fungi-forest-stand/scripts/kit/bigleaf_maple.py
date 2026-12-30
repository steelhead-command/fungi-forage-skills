"""Kit asset: bigleaf maple (Acer macrophyllum), new 31 Oct 2026 for alder_creek (second gen) on the beech builder
(cascade_broadleaf.py). species.py tell (Content/trees.json): "Several trunks under a domed crown; corky ridged bark
covered with moss and licorice fern; huge 5-lobed leaves, 10 to 30 cm".
Checked against the alder_creek photos (canopy_01-04, ground_closeup_01 looked at only (CC BY-SA); light_01 PD
silhouette): a short bole splitting low into several thick, leaning, arching stems, long low limbs sweeping out, the
stems and limbs thick with moss, grey-brown ridged bark where bare, a broad dome of big palmate leaves in loose
layers (sun through it, light_01); summer green.
Variants: A 14 m (fill), B 8 m (the game's stand trees: several stems from ~1.3 m, low sweeping limbs), C 4.5 m young,
D sapling 2 m. Opposite leaves, 16-26 cm across at LOD 0 [p all].
  zsh run_heavy.zsh kit-bigleaf_maple kit/build_asset.py -- bigleaf_maple --samples 32"""
import kit_common as kc
import beech as B
import cascade_broadleaf as cb

VARIANTS = {
    "A": dict(seed=311, H=14.0, r0=0.26, fork=0.22, leads=(3, 4), Rc=5.5, flare=0.6, dens=0.9, lean=(0.5, 3.0)),
    "B": dict(seed=313, H=8.0, r0=0.17, fork=0.16, leads=(3, 5), Rc=3.8, flare=0.6, dens=0.9, lean=(0.5, 3.0)),
    "C": dict(seed=317, H=4.5, r0=0.08, fork=0.25, leads=(2, 3), Rc=2.2, flare=0.4, dens=0.9, lean=(1.0, 4.0)),
    "D": dict(seed=331, H=2.0, r0=0.02, fork=1.0, leads=(1, 1), Rc=0.9, flare=0.2, dens=0.8, lean=(1.0, 6.0), sapling=True),
}
LOD = B.LOD
MATS = B.MATS
_spray = cb.spray_maker("bigleaf_maple", cb.maple_leaf, {0: 3, 1: 2, 2: 2}, {0: (0.16, 0.26), 1: (0.2, 0.3), 2: (0.26, 0.36)},
                        (0.25, 0.45), opposite=True, cull=0.15)


def materials(barks):
    MATS.clear()
    moss_bark = cb.bark("bigleaf_maple_bark", "#6B5E4E", "#857868", "#3E362E", "#8A8C74", moss=("#3A4E1A", "#62762E"),
                        moss_foot=(1.5, 4.0), moss_cover=0.55, grooves=0.5)
    MATS.update(
        leaf=kc.foliage_mat("bigleaf_maple_leaf", "#40642A", "#86A044", tip="#98B04E", trans=0.55, rough=0.5, sss=0.15,
                            spec=0.3, shade_k=0.55, inner="#16240C", tv_col="#6E8A3A", tv_k=0.35),
        twig=kc.wood_mat("bigleaf_maple_twig", "#4A4034", "#665A4A", rough=0.7),
        bark=moss_bark,
        limb=moss_bark,      # the limbs carry the moss too (tell) [p]
        branch=kc.wood_mat("bigleaf_maple_branch", "#4E4A36", "#6A6646", rough=0.75),
    )
    return MATS


def protos(quality):
    return kc.source(f"src_bigleaf_maple_spray_q{quality}", [_spray(500 + i, quality) for i in range(4)])


def build(name, var="A", lod=0):
    return cb.build(VARIANTS, name, var, lod)


PREVIEW = cb.preview(12.0)
