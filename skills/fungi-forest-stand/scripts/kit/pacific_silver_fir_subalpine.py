"""Kit asset: Pacific silver fir (Abies amabilis), SUBALPINE form, built 31 Oct 2026 for snowmelt_hollow gen2 on the
pacific_silver_fir builder (that kit's firs are 24-30 m forest trees with clear boles; this stand's photos show
something else). species.py tell (Content/trees.json): "A spire, becoming flat-topped; light grey smooth bark with
resin blisters; short stiff branches at right angles and upright cones".
Checked against the stand's photos (photo-library/silver_fir_heights/snowmelt_hollow): eye_level_02 (PD, Paradise,
Mt Rainier) and floor_45_01 (PD, Indian Henry's) show narrow dark spires standing in snow and meadow, live limbs
almost to the ground, in clumps with open gaps; canopy_01 (PD, Mt Hood) dense dark spires with level stiff limbs.
The game's own stand trees here are 3.7-6.3 game units tall, which is also what the hunt camera can show whole at
5-16 m (frame top ~3.2 m at 5.5 m, ~4.6 m at 14 m, ~7.3 m at 30 m) [p].
Drawn here [p all]: short stout spires, crown from ~10 % of the height (a short visible foot for the finds), narrow
(Rk 0.19-0.26), dense flat sprays, lower limbs drooping a little, a few upright purple-black cones on the top whorls
of S / U (tell), the same smooth grey blistered bark as the forest form.
s1 (builder look at s0: sparse see-through tiers, the trunk a pole through them; photos: dense opaque
near-black spires) -> 6-8 limbs a whorl, whorls ~40 % closer, ~1.8x sprays, crowns ~15 % wider [p].
Variants: S 5.6 m, T 4.0 m, U 8.5 m, W 12 m (far clumps). LOD 0 hero, 1 mid, 2 far.
  zsh run_heavy.zsh kit-pacific_silver_fir_subalpine kit/build_asset.py -- pacific_silver_fir_subalpine"""
import pacific_silver_fir as psf

SP = dict(psf.SP)
SP.update(name="silver_fir_sub", needle=("#2E4A2C", "#42603A"), tip="#6E8C4E")   # eye_level_02: darker spires [p]
VARIANTS = {
    "S": dict(seed=61, H=5.6, r0=0.19, cb=0.10, Rk=0.28, whorl=(0.18, 0.28), flat=0.0, dens=3.2, mature=True, nb=(6, 8), cones=6),
    "T": dict(seed=67, H=4.0, r0=0.15, cb=0.08, Rk=0.30, whorl=(0.16, 0.25), flat=0.0, dens=3.4, mature=True),
    "U": dict(seed=71, H=8.5, r0=0.25, cb=0.12, Rk=0.29, whorl=(0.22, 0.34), flat=0.0, dens=3.0, mature=True, nb=(6, 8), cones=8),
    "W": dict(seed=73, H=12.0, r0=0.30, cb=0.14, Rk=0.22, whorl=(0.26, 0.40), flat=0.15, dens=2.6, mature=True),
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
    hero=[("T", -3.0, 0.4), ("S", 0.2, 1.2), ("U", 3.8, 2.6), ("W", -7.5, 6.0)],
    back=[("S", 1, -6, 10), ("T", 1, 6, 11), ("U", 1, -1, 15), ("W", 2, 10, 22), ("S", 2, 3, 24), ("U", 2, -12, 26)]
         + [("STUW"[i % 4], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -14.0, 1.8), target=(0.6, 0.0, 3.6), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.8, -3.2, 1.4), target=(0.2, 1.2, 1.8), lens=24.0, size=(900, 1200)),
    fog=0.004, far=0.008,
)
