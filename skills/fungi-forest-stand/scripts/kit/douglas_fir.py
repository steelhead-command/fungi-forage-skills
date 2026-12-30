"""Kit asset: Douglas-fir (Pseudotsuga menziesii), built 31 Oct 2026 for douglas_fir_stand gen2 (the kit had no
Cascade lowland tree) on the pacific_silver_fir builder. species.py tell (Content/trees.json): "Narrow to broad cone,
flattened or irregular with age; old bark corky with deep vertical grooves; hanging cones with three-pointed bracts".
Checked against the stand's photos (photo-library/cascade_lowland/douglas_fir_stand: eye_level_01 dense young
yellow-green spires from above, light_01/02/03 straight trunks with live limbs low on the younger trees, eye_level_02
(PD) a deeply furrowed red-brown bole: the bark texture via gen2/make_tex.py -> _tex/douglas_bark_*).
Drawn here [p all]: a straight stem to a pointed leader; whorls of 4-6 limbs angled a little upward, the lower ones
sagging with upturned tips; side shoots hanging slightly; foliage = sprays with needles all round the twig (not flat
like the true firs), yellow-green with fresh paler tips; small hanging brown cones under the outer limbs; the pole tree
carries the furrowed photo bark, the young ones smooth grey-brown bark with resin blisters.
Variants: A pole 14 m (clear lower bole, furrowed), B young 8 m (cones), C sapling 4.5 m, D seedling 1.6 m, E old 34 m (1.5 m stem; 31 Oct fix pass). The stand
scales them to the game's tree heights so whole crowns fit the hunt frame (MacBook eye note 31 Oct).
  zsh run_heavy.zsh kit-douglas_fir kit/build_asset.py -- douglas_fir"""
import pacific_silver_fir as psf

SP = dict(name="douglas_fir", bark=("#6A5E52", "#5E5248"), lichen=("#9DA593", "#B4B8A4"), lichen_amt=0.45,
          needle=("#3C5A2E", "#56763A"), tip="#86A250", under="#7E967A", photo_bark=True, photo_pre="douglas_bark",
          radial=True, nlen=1.0, cone=("#6A4E36", "#8A6A48"))
_DF = dict(elev=(-2, 10), elev_top=10.0, droop=0.10, tipcurve=0.16, shoot_droop=0.07, flat=0.0, nb=(3, 5))
# d1 (stand scratch 2: young trees read as flat fir tiers, Norfolk-pine like; the photos show full, less tiered
# crowns): limbs every 0.24-0.38 m in threes to fives (between-whorl limbs), foliage density 0.85x [p]
VARIANTS = {
    "A": dict(_DF, seed=61, H=14.0, r0=0.20, cb=0.26, Rk=0.21, whorl=(0.3, 0.46), dens=0.65, mature=True, old=True,
              hang_cones=10),
    "B": dict(_DF, seed=67, H=8.0, r0=0.12, cb=0.07, Rk=0.27, whorl=(0.24, 0.38), dens=0.85, hang_cones=8),
    "C": dict(_DF, seed=71, H=4.5, r0=0.07, cb=0.04, Rk=0.29, whorl=(0.2, 0.32), dens=0.9),
    "D": dict(_DF, seed=73, H=1.6, r0=0.03, cb=0.05, Rk=0.33, whorl=(0.18, 0.28), dens=1.0),
    # E (31 Oct fix pass, Luke's MacBook note: tall old Douglas-firs with thick furrowed red-brown trunks 1-2 m;
    # eye_level_01 / light_02 / ground_closeup_04 old-growth boles): an old tree, 34 m, 1.5 m stem with a wide root
    # flare, the furrowed photo bark, dead stubs on the clear bole, a high, sparse crown of long drooping limbs with
    # upturned tips. Its crown base (13 % of H at scale 1) is drawn low so the stand can scale each tree to put the
    # crown's underside at the hunt frame's top edge (some crown in view) [p all]
    "E": dict(_DF, seed=79, H=34.0, r0=0.75, cb=0.13, Rk=0.16, whorl=(0.5, 0.75), dens=0.6, mature=True, old=True,
              flare=0.7, droop=0.2, elev=(-8, 6), hang_cones=16),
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
    hero=[("B", -2.6, 1.2), ("C", 0.8, 0.6), ("D", 2.4, -0.6), ("A", 5.6, 4.0)],
    back=[("C", 1, -6, 9), ("D", 1, 6, 11), ("B", 1, -1, 14), ("A", 1, 9, 16), ("B", 2, -11, 20), ("C", 2, 3, 22),
          ("A", 2, -5, 26), ("B", 2, 8, 30), ("A", 2, 16, 27)]
         + [("ABC"[i % 3], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -14.0, 2.2), target=(0.6, 0.0, 3.6), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.2, -3.2, 1.6), target=(-2.6, 1.2, 2.0), lens=24.0, size=(900, 1200)),
    fog=0.006, far=0.01,
)
