"""Kit asset: noble fir (Abies procera), built 31 Oct 2026 for silver_fir_slope gen2 on the pacific_silver_fir builder.
species.py tell (Content/trees.json): "A spire; thick bark, deeply furrowed with age; big upright cones with bracts
folded over the scales". Checked against the stand's photos: eye_level_02 (PD, USDA 1945: a big noble fir bole with
thick, deeply furrowed plated bark; used as the bark texture via make_tex.py -> _tex/noble_bark_*), canopy_02/03
(blue-green spires from above).
Drawn here [p all]: mature trees with a long clear bole (crown from ~half the height), dead stubs below, the furrowed
photo bark; young trees smooth grey (the furrows come with age, tell) with bluer needles than the silver fir.
Variants: A mature 34 m, B young 3.4 m, C young 2.0 m. LOD 0 hero, 1 mid, 2 far.
  zsh run_heavy.zsh kit-noble_fir kit/build_asset.py -- noble_fir"""
import pacific_silver_fir as psf

SP = dict(name="noble_fir", bark=("#8C877E", "#7A756C"), lichen=("#B4B8A4", "#C2C4B2"), lichen_amt=0.5,
          needle=("#3E5748", "#56705C"), tip="#86A07C", under="#A8BAB4", photo_bark=True)
VARIANTS = {
    "A": dict(seed=41, H=34.0, r0=0.32, cb=0.50, Rk=0.11, whorl=(0.6, 0.9), flat=0.0, dens=0.5, mature=True, old=True),
    "B": dict(seed=47, H=3.4, r0=0.055, cb=0.03, Rk=0.30, whorl=(0.24, 0.36), flat=0.0, dens=1.3, cones=4),
    "C": dict(seed=53, H=2.0, r0=0.036, cb=0.02, Rk=0.32, whorl=(0.18, 0.28), flat=0.0, dens=1.3),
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
    hero=[("B", -2.4, 0.2), ("C", 0.6, 0.9), ("A", 4.2, 2.2), ("B", -5.2, 3.0)],
    back=[("B", 1, -6, 9), ("C", 1, 6, 11), ("A", 1, -1, 14), ("B", 2, -11, 20), ("C", 2, 3, 22), ("A", 2, 11, 18),
          ("A", 2, -5, 26), ("B", 2, 8, 30), ("A", 2, 16, 27)]
         + [("ABC"[i % 3], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -9.5, 1.6), target=(0.6, 0.0, 1.9), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(2.2, -2.0, 1.5), target=(4.2, 2.2, 1.4), lens=24.0, size=(900, 1200)),
    fog=0.006, far=0.01,
)
