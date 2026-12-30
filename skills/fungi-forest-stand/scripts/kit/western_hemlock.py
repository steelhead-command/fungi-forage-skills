"""Kit asset: western hemlock (Tsuga heterophylla), built 31 Oct 2026 for douglas_fir_stand gen2 (the stand's second
species; silver_fir_slope / noble_fir_stand drew it as a pano lathe tree) on the pacific_silver_fir builder.
species.py tell (Content/trees.json): "Narrow cone with a drooping leader; grey-brown scaly bark striped with vertical
furrows; droopy branch tips and small cones about 2 cm". Checked against the stand's photos (light_01/03: dark
shade-held conifers under the taller firs, eye_level_02: dark feathery crowns behind the trail).
Drawn here [p all]: a straight stem whose leader bends over to one side; limbs angled down with drooping tips and
hanging side shoots (a soft, feathery outline); short flat two-ranked needles, dark green with a whitish underside;
a few tiny cones at the shoot tips; grey-brown smooth-to-scaly bark (no texture-licensed hemlock bark photo here).
Variants: A 12 m (crown from 15 %), B 6 m, C 3 m shade sapling. The stand scales them to the game's tree heights.
  zsh run_heavy.zsh kit-western_hemlock kit/build_asset.py -- western_hemlock"""
import pacific_silver_fir as psf

SP = dict(name="western_hemlock", bark=("#6E655A", "#5E564B"), lichen=("#9DA593", "#B4B8A4"), lichen_amt=0.6,
          needle=("#2C4628", "#42603A"), tip="#6A8A46", under="#A4B8A8", photo_bark=False, nlen=0.55,
          cone=("#6A5238", "#7E6446"))
_WH = dict(elev=(-16, -3), droop=0.16, tipcurve=0.0, shoot_droop=0.16, flat=0.0)
VARIANTS = {
    "A": dict(_WH, seed=81, H=12.0, r0=0.17, cb=0.15, Rk=0.24, whorl=(0.34, 0.55), dens=0.95, mature=True,
              lead_droop=0.75, hang_cones=14),
    "B": dict(_WH, seed=83, H=6.0, r0=0.09, cb=0.05, Rk=0.27, whorl=(0.28, 0.42), dens=1.1, lead_droop=0.5,
              hang_cones=8),
    "C": dict(_WH, seed=89, H=3.0, r0=0.05, cb=0.05, Rk=0.33, whorl=(0.22, 0.34), dens=1.0, lead_droop=0.35),
}
LOD = psf.LOD
MATS = psf.MATS


def materials(barks):
    return psf.make_materials(SP)


def protos(quality):
    return psf.make_protos(quality, SP)


def build(name, var="A", lod=0):
    return psf.build_fir(name, VARIANTS[var], lod, "bark")


PREVIEW = dict(
    hero=[("B", -2.4, 1.0), ("C", 0.8, 0.4), ("A", 5.0, 3.6)],
    back=[("C", 1, -6, 9), ("B", 1, 6, 11), ("A", 1, -1, 14), ("B", 2, -11, 20), ("C", 2, 3, 22), ("A", 2, 11, 18),
          ("A", 2, -5, 26), ("B", 2, 8, 30)]
         + [("ABC"[i % 3], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -14.0, 2.2), target=(0.6, 0.0, 3.4), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.2, -3.0, 1.6), target=(-2.4, 1.0, 2.0), lens=24.0, size=(900, 1200)),
    fog=0.006, far=0.01,
)
