"""Kit asset: western red cedar (Thuja plicata), built 31 Oct 2026 for chanterelle_slope gen2 (the game's stand has 4
cedars, one in view 0; the kit had none) on the pacific_silver_fir builder (+ its optional keys flare / spike, defaults
unchanged). species.py tell (Content/trees.json): "Conical to irregular, old trees with many leaders and dead spike
tops; fibrous bark peeling in long strips, the base often buttressed; branches arching up with hanging flat sprays".
Checked against the stand's photos (photo-library/cascade_lowland/chanterelle_slope: eye_level_02 (PD) a sunlit
red-brown stringy trunk among the dark mossy boles -> the bark texture via gen2/make_tex.py -> _tex/cedar_bark_*;
eye_level_01/03, floor_45_02 lacy yellow-green flat sprays in the shade layer).
Drawn here [p all]: a straight, strongly flared (buttressed) stem; limbs leave the stem drooping then arch up at the
tips; side shoots hang (flat sprays hanging off the limbs); foliage = flat lacy sprays of very short scale-like
leaves (the fir spray with needles 0.32x long, two-ranked, not radial), yellow-green with a paler tip; the old tree
carries a short bare grey spike top over the live crown; red-brown photo bark on A / B, smooth red-brown on C.
Variants: A old 14 m (buttress, spike top), B young 7 m, C sapling 3 m. The stand scales them to the game's tree
heights so whole crowns fit the hunt frame (MacBook eye note 31 Oct).
c1 (builder look at c0, rounds_c0/: read as a sparse spiky spruce, tiered, needles visible): foliage 1.6-2.1x
denser, limbs ~25 % closer, crowns ~12 % wider, sprays hang more, scale leaves 0.5x long, yellower green [p].
  zsh run_heavy.zsh kit-western_red_cedar kit/build_asset.py -- western_red_cedar --samples 32"""
import pacific_silver_fir as psf

SP = dict(name="western_red_cedar", bark=("#80584A", "#93715C"), lichen=("#9C8A7A", "#B09C8A"), lichen_amt=0.3,
          needle=("#557A32", "#6A8A3C"), tip="#94AE52", under="#7E9064", photo_bark=True, photo_pre="cedar_bark",
          radial=False, nlen=0.5, cone=("#6A5238", "#7E6446"))
_RC = dict(elev=(-26, -12), elev_top=20.0, droop=0.08, tipcurve=0.36, shoot_droop=0.42, flat=0.0, nb=(4, 6))
VARIANTS = {
    "A": dict(_RC, seed=91, H=14.0, r0=0.24, cb=0.14, Rk=0.29, whorl=(0.24, 0.36), dens=2.0, mature=True, old=True,
              flare=1.1, spike=0.07),
    "B": dict(_RC, seed=97, H=7.0, r0=0.13, cb=0.04, Rk=0.33, whorl=(0.18, 0.28), dens=1.7, old=True, flare=0.6),
    "C": dict(_RC, seed=101, H=3.0, r0=0.055, cb=0.04, Rk=0.36, whorl=(0.16, 0.25), dens=1.6, flare=0.35),
}
LOD = psf.LOD
MATS = psf.MATS


def materials(barks):
    return psf.make_materials(SP)


def protos(quality):
    return psf.make_protos(quality, SP)


def build(name, var="A", lod=0):
    v = VARIANTS[var]
    return psf.build_fir(name, v, lod, "bark_old" if v.get("old") else "bark")


PREVIEW = dict(
    hero=[("B", -2.4, 1.0), ("C", 0.8, 0.4), ("A", 5.0, 3.6)],
    back=[("C", 1, -6, 9), ("B", 1, 6, 11), ("A", 1, -1, 14), ("B", 2, -11, 20), ("C", 2, 3, 22), ("A", 2, 11, 18),
          ("A", 2, -5, 26), ("B", 2, 8, 30)]
         + [("ABC"[i % 3], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -14.0, 2.2), target=(0.6, 0.0, 3.4), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.2, -3.0, 1.6), target=(-2.4, 1.0, 2.0), lens=24.0, size=(900, 1200)),
    fog=0.006, far=0.01,
)
