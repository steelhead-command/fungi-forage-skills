"""Kit asset: noble fir (Abies procera), SUBALPINE form, built 31 Oct 2026 for snowmelt_hollow gen2 on the
pacific_silver_fir builder. species.py tell (Content/trees.json): "A spire; thick bark, deeply furrowed with age; big
upright cones with bracts folded over the scales". The stand's photos (eye_level_02, floor_45_01, canopy_01; see
pacific_silver_fir_subalpine.py) show short dense spires to the ground in snow and meadow; these are small trees, so
the bark stays the young smooth grey (the furrows come with age, tell) and the needles the noble fir kit's bluer
green [p all]. s1 (builder look at s0: sparse see-through tiers, the trunk a pole through them; photos: dense opaque
near-black spires) -> 6-8 limbs a whorl, whorls ~40 % closer, ~1.8x sprays, crowns ~15 % wider [p].
Variants: S 5.2 m, T 3.9 m, U 8.0 m (cones on S / U). LOD 0 hero, 1 mid, 2 far.
  zsh run_heavy.zsh kit-noble_fir_subalpine kit/build_asset.py -- noble_fir_subalpine"""
import noble_fir as nbf
import pacific_silver_fir as psf

SP = dict(nbf.SP)
SP.update(name="noble_fir_sub", photo_bark=False)
VARIANTS = {
    "S": dict(seed=81, H=5.2, r0=0.19, cb=0.10, Rk=0.27, whorl=(0.18, 0.28), flat=0.0, dens=3.2, mature=True, nb=(6, 8), cones=4),
    "T": dict(seed=83, H=3.9, r0=0.15, cb=0.08, Rk=0.29, whorl=(0.16, 0.25), flat=0.0, dens=3.4, mature=True),
    "U": dict(seed=89, H=8.0, r0=0.24, cb=0.12, Rk=0.24, whorl=(0.22, 0.34), flat=0.0, dens=3.0, mature=True, nb=(6, 8), cones=6),
}
LOD = psf.LOD
MATS = psf.MATS


def materials(barks):
    return psf.make_materials(SP)


def protos(quality):
    return psf.make_protos(quality, SP)


def build(name, var="S", lod=0):
    return psf.build_fir(name, VARIANTS[var], lod, "bark")


PREVIEW = dict(
    hero=[("T", -3.0, 0.4), ("S", 0.2, 1.2), ("U", 3.8, 2.6)],
    back=[("S", 1, -6, 10), ("T", 1, 6, 11), ("U", 1, -1, 15), ("U", 2, 10, 22), ("S", 2, 3, 24)]
         + [("STU"[i % 3], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -14.0, 1.8), target=(0.6, 0.0, 3.6), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.8, -3.2, 1.4), target=(0.2, 1.2, 1.8), lens=24.0, size=(900, 1200)),
    fog=0.004, far=0.008,
)
