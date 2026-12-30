"""Step 2: the species table for the ecotype kits (plain python, imported by trees.py inside Blender).

What is SOURCED: only the qualitative tells in Content/trees.json (crown shape, bark, needles/leaves, cones), each quoted
in `tell` below with that file as the source. Every NUMBER here is a drawing choice [p]: heights, radii, tier counts,
droop, hexes. Hexes are starting points grown from Art/forest/kit.py (the gated clay kit) and crisp_forest_pano.py (the
Spruce and moss forest); match them to the stand's own photos (SKILL step 3, compare_to_reference.py) before the critic,
and write what you changed into LESSONS.md. Never add a botanical fact here without a source in Content/trees.json or a
quoted source line in LESSONS.md.

kind: spire (tiered conifer skirts, from crisp_forest_pano.build_trees), pine (bare trunk + domed puff crown), broad
(trunk + limbs + leaf-cluster crown, from kit.puff_crown). Heights are real-world scale [p] (the Spruce and moss forest
used 26 m trunks with crowns above the frame), not the game's 4-7 m sprite heights.
"""

ECOTYPES = {
    "nordic_woods": ["scots_pine", "silver_birch", "beech", "norway_spruce"],
    "cascade_lowland": ["douglas_fir", "western_hemlock", "western_red_cedar", "red_alder", "bigleaf_maple"],
    "silver_fir_heights": ["pacific_silver_fir", "noble_fir", "western_hemlock"],
}

# bark: base (light, dark) hexes [p], lichen hexes + amount [p], grooves (count range, depth share) [p], plates [p],
#       upper = (hex, from height share) for a second bark colour higher up [p], base_dark = (hex, up to m) [p]
# crown: zb/zt (crown base/top in m) [p], Rb (base radius m) [p], tiers [p], droop [p], wob [p], hexes (light, dark) [p]
SPECIES = {
    "norway_spruce": dict(
        kind="spire", H=26.0, r_k=1.0,
        tell="Conic, upper branches level and lower ones drooping, branchlets hanging; orange-brown finely flaking bark, "
             "later grey-brown and scaly; long hanging cones, 12 to 16 cm",
        bark=dict(base=("#6C6A64", "#8A8780"), lichen=("#9DA593", "#BCC1AE"), lichen_amt=1.1, grooves=(4, 6), gdepth=0.03,
                  plates=0.02, upper=("#8C5F3F", 0.35)),
        crown=dict(zb=(7.0, 10.5), zt=(19.0, 24.0), Rb=(0.9, 1.4), tiers=(7, 10), droop=0.35, wob=0.12,
                   hexes=("#52703A", "#3F5A30")),
        twigs=True, cones="long"),
    "scots_pine": dict(
        kind="pine", H=22.0, r_k=1.0,
        tell="Bare lower trunk under a crown domed or even flat-topped with age; orange-red flaking bark above, thick "
             "grey-brown plates below; needles in pairs",
        bark=dict(base=("#6B5D50", "#5A4E43"), lichen=("#9DA593", "#B9BEAA"), lichen_amt=0.5, grooves=(6, 8), gdepth=0.05,
                  plates=0.06, upper=("#C0703A", 0.45)),
        crown=dict(zb=(13.0, 16.0), zt=(19.0, 23.0), Rb=(2.2, 3.2), puffs=(7, 11), flat=0.55, wob=0.14,
                   hexes=("#68834A", "#4F6B3B")),
        twigs=False, cones=None),
    "silver_birch": dict(
        kind="broad", H=18.0, r_k=0.75,
        tell="Narrow with drooping branches; white bark, black and rugged at the base with dark diamond fissures; small "
             "dark warts on the twigs",
        bark=dict(base=("#F3F1EA", "#E6E3D9"), lichen=("#D8DAD0", "#C9CCC0"), lichen_amt=0.2, grooves=(0, 1), gdepth=0.0,
                  plates=0.0, base_dark=("#2E2925", 1.2), lenticels="#3A3530", diamonds="#2E2925"),
        crown=dict(cz=0.70, rad=(2.4, 2.2, 4.5), puffs=58, pr=0.6, limbs=12, side=4, weep=True, hexes=("#7A9444", "#5A7632"),  # round 2 [p]
                   fall=("#E2B43A", "#D39A2E")),
        twigs=False, cones=None),
    "beech": dict(
        kind="broad", H=24.0, r_k=1.15,
        tell="Huge domed crown; smooth, thin grey bark; wavy leaf edge and torpedo-shaped buds",
        bark=dict(base=("#8F8D87", "#A09E97"), lichen=("#B6B4AB", "#C4C2B8"), lichen_amt=0.5, grooves=(0, 1), gdepth=0.0,
                  plates=0.0, smooth=True),
        crown=dict(cz=0.66, rad=(6.5, 6.0, 5.5), puffs=34, pr=1.9, limbs=9, weep=False, hexes=("#7E9A44", "#64843A"),
                   fall=("#C2702E", "#A85A26")),
        twigs=False, cones=None),
    "douglas_fir": dict(
        kind="spire", H=40.0, r_k=1.35,
        tell="Narrow to broad cone, flattened or irregular with age; old bark corky with deep vertical grooves; hanging "
             "cones with three-pointed bracts",
        bark=dict(base=("#6E5240", "#5A4234"), lichen=("#9DA593", "#B4B8A4"), lichen_amt=0.5, grooves=(9, 12), gdepth=0.10,
                  plates=0.04),
        crown=dict(zb=(14.0, 20.0), zt=(34.0, 40.0), Rb=(2.4, 3.4), tiers=(9, 12), droop=0.25, wob=0.18,
                   hexes=("#5D7B3B", "#46622F")),
        twigs=True, cones="hang"),
    "western_hemlock": dict(
        kind="spire", H=32.0, r_k=1.05,
        tell="Narrow cone with a drooping leader; grey-brown scaly bark striped with vertical furrows; droopy branch tips "
             "and small cones about 2 cm",
        bark=dict(base=("#73695D", "#615849"), lichen=("#9DA593", "#B4B8A4"), lichen_amt=0.7, grooves=(6, 9), gdepth=0.045,
                  plates=0.03),
        crown=dict(zb=(6.0, 10.0), zt=(26.0, 31.0), Rb=(2.0, 2.8), tiers=(10, 13), droop=0.5, wob=0.10, leader_droop=True,
                   hexes=("#64823F", "#4C6C35")),
        twigs=True, cones="tiny"),
    "western_red_cedar": dict(
        kind="spire", H=35.0, r_k=1.5,
        tell="Conical to irregular, old trees with many leaders and dead spike tops; fibrous bark peeling in long strips, "
             "the base often buttressed; branches arching up with hanging flat sprays",
        bark=dict(base=("#80584A", "#93715C"), lichen=("#9C8A7A", "#B09C8A"), lichen_amt=0.3, grooves=(14, 20), gdepth=0.03,
                  plates=0.0, strips=True, buttress=0.75),
        crown=dict(zb=(8.0, 12.0), zt=(28.0, 34.0), Rb=(2.6, 3.4), tiers=(8, 10), droop=-0.15, wob=0.22, spike=True,
                   hexes=("#6F8B41", "#557336")),
        twigs=True, cones=None),
    "red_alder": dict(
        kind="broad", H=20.0, r_k=0.8,
        tell="Thin, smooth grey bark, often near-white with lichen; catkins and cone-like seed parts through winter",
        bark=dict(base=("#ADAB9F", "#9F9D92"), lichen=("#E6E4DA", "#D8D6CC"), lichen_amt=1.4, grooves=(0, 1), gdepth=0.0,
                  plates=0.0, smooth=True),
        crown=dict(cz=0.72, rad=(3.0, 2.8, 4.0), puffs=24, pr=1.25, limbs=7, weep=False, hexes=("#7A9440", "#5E7E34"),
                   fall=("#807E46", "#6A6838")),
        twigs=False, cones=None),
    "bigleaf_maple": dict(
        kind="broad", H=22.0, r_k=0.85, stems=3,
        tell="Several trunks under a domed crown; corky ridged bark covered with moss and licorice fern; huge 5-lobed "
             "leaves, 10 to 30 cm",
        bark=dict(base=("#6B5E4E", "#5C5043"), lichen=("#6E8A3A", "#58742E"), lichen_amt=1.6, grooves=(7, 10), gdepth=0.05,
                  plates=0.02),
        crown=dict(cz=0.68, rad=(6.0, 5.5, 4.5), puffs=28, pr=1.9, limbs=9, weep=False, hexes=("#7E9844", "#66863A"),
                   fall=("#E8A23C", "#D98A2A")),
        twigs=False, cones=None),
    "pacific_silver_fir": dict(
        kind="spire", H=34.0, r_k=0.95,
        tell="A spire, becoming flat-topped; light grey smooth bark with resin blisters; short stiff branches at right "
             "angles and upright cones",
        bark=dict(base=("#A29F97", "#94918A"), lichen=("#C6C2B6", "#D2CEC2"), lichen_amt=0.6, grooves=(0, 1), gdepth=0.0,
                  plates=0.0, smooth=True, blisters="#C6C2B6"),
        crown=dict(zb=(5.0, 9.0), zt=(28.0, 33.0), Rb=(1.6, 2.2), tiers=(11, 14), droop=0.02, wob=0.08,
                   hexes=("#4F6D3F", "#3D5934")),
        twigs=True, cones="upright"),
    "noble_fir": dict(
        kind="spire", H=40.0, r_k=1.2,
        tell="A spire; thick bark, deeply furrowed with age; big upright cones with bracts folded over the scales",
        bark=dict(base=("#6F665D", "#5E564E"), lichen=("#9DA593", "#B4B8A4"), lichen_amt=0.5, grooves=(8, 11), gdepth=0.08,
                  plates=0.03),
        crown=dict(zb=(10.0, 15.0), zt=(34.0, 39.0), Rb=(1.8, 2.5), tiers=(10, 13), droop=0.0, wob=0.08,
                   hexes=("#5C795C", "#4A6550")),
        twigs=True, cones="bigup"),
}

# Ground per maps.json `ground` [p]: base litter hexes, moss share, fern share, what lies on it. Match to the photos.
GROUND = {
    "conifer": dict(moss=0.75, litter=("#5E4430", "#7E5C3D"), needles=True, leaves=0.05, ferns=0.4, shrubs="bilberry"),
    "pine": dict(moss=0.35, litter=("#7A6448", "#9A8060"), needles=True, leaves=0.02, ferns=0.0, shrubs="heather",
                 lichen_floor=0.4,
                 # round 1 (critic 30 Oct: felt-green floor) [p all]: muted moss, flatter relief, a near-camera scatter
                 moss_hex=("#5C6838", "#78804A"), sat=0.7, sheen=0.25, relief_k=0.35,
                 hi=0.3, bare=0.25,                                # round 2: fewer lime highlights, ~25 % bare litter/soil
                 floor=dict(needles=((1.0, 4.5, 1500), (4.5, 8.0, 750), (8.0, 14.0, 320)), needle_len=(0.035, 0.06),
                            clumps=((1.0, 14.0, 7.0), (14.0, 30.0, 3.5)), cover=-0.2, twigs=5.0, cones=3.0,
                            leaf=(("#56723A", "#3C5428"), "#7A5A38"), needle_hex=(("#8E6C47", "#6B5238"), "#7E776B"))),
    "birch": dict(moss=0.35, litter=("#5E5036", "#7C6A46"), needles=False, leaves=0.6, ferns=0.3, shrubs="grass"),
    "beech": dict(moss=0.08, litter=("#6A4E34", "#946A40"), needles=False, leaves=1.0, ferns=0.1, shrubs=None),
    "alder": dict(moss=0.45, litter=("#4A3E30", "#62523C"), needles=False, leaves=0.7, ferns=0.8, shrubs="fern"),
}
SNOW = dict(hexes=("#F4F5F2", "#E3E8EE"), cover=0.85, crown_cap=0.5)   # [p]


def check():
    """Every kit species has a table row and a tell; returns the lines smoke.zsh prints."""
    import json
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    rows = json.load(open(os.path.join(here, "..", "..", "..", "..", "Content", "trees.json")))
    tells = {r["id"]: r["tells"] for r in rows}
    out = []
    for eco, kit in ECOTYPES.items():
        for sp in kit:
            ok = sp in SPECIES and SPECIES[sp]["tell"].split(";")[0] in tells.get(sp, "")
            out.append("%s %s %s" % ("PASS" if ok else "FAIL", eco, sp))
    return out


if __name__ == "__main__":
    print("\n".join(check()))
