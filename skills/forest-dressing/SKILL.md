---
name: forest-dressing
description: "Dress a baked phone forest (scene.v1/v2) so it reads as a real place you hunt through: Luke's field photos to tileable textures, tree variety (birch bark and crowns, spruce shapes, height and lean), stumps and logs, fern and bilberry cover that hides finds without covering them, ground detail near finds, stream banks, and a far background. It also covers judging the result from every flown view with blind critics. Use for 'dress the forest', 'trees look like poles', 'more varied spruces', 'fern cover', 'hiding the mushrooms', 'make the background beautiful', 'field photos as textures', or a multi-view realism pass on Alder creek or a new forest. Not for the first bake and export (blender-to-phone) or the finds themselves (break-line, fungi-mushroom-builder)."
---

# forest-dressing

Version 0.3, 6 Nov 2026 (W27 skill review). 0.1 W12 (Alder creek, mini); 0.2 W13 (visibility in the engine); 0.3 folds the W12-W13 lessons into the recipe, adds the see-through test from the no-clip fix (ls/v5-alder-noclip) and points Oregon stands (V29) at the stand generator.
A new find's whole path into the engine: `.claude/skills/pick-feel/references/new-find.md` (this skill is its step 4).
Sources: `Art/engine/alder_creek/STEP-W12.md`, `fieldtex/README.md`; scripts `Art/engine/alder_creek/tools/w12.py`, `w12_usd.py`, `w12_sheet.py`, `run_w12.zsh`.

## Rules (quoted from DECISIONS-V5)
- V20: "trees tonight alongside the pick: better birch bark, more varied spruces, field photos as textures ... judged from every flown viewpoint: "what is texture and what is not? If there's any clipping, make sure the stumps are right, make sure the trees are right, make sure foliage looks good, and make sure backgrounds look beautiful", "accurate fern cover, so we really get the idea that you're hunting". Hiding: "Mushrooms aren't really in ferns, but they can be close to ferns. Sometimes they're around the area, just right in the open.""
- scene.v2: each find's `visibility` is "open" or "near_cover" (never inside a fern); about 1 in 3 are open.
- V14: the baked world stays. V44: every place is baked in Blender and drawn unlit; no live lighting.
- V29: the Oregon map's stands (old growth, new growth 33-51 years (V42), timber plantation, alder creek, burn) are cut from one height grid; they are built by the Oregon stand generator (blender-to-phone, W18), which takes this skill's rules as presets per habitat.
- V41 / V43: a species only in stands where a source says; the red belt on dead logs with its own chance per log spot. Finds placement is the generator's finds table, never a guess here.

## Recipe
1. **Field photos to textures** (local-materials skill): survey every photo for usable, evenly lit, roughly front-facing patches. Crop at full resolution, make tileable 2048 sets, check seams on a 2×2 repeat, and write a README with the source, crop box, date, GPS and a scale estimate. Never edit or move Luke's photo folder. Photos live in `~/YOUR-FOLDER/Field-Photos/` (index: its README.md); Luke drops new ones in `New photos - drop here/` (Desktop shortcut "Fungi photos - drop here"). Check that folder at the start of every card and index any new file in the README (6 Nov: "Photo should be discoverable."). The mini has no copy: send the needed photos with their sha256. Say honestly what the photos lack (in Alder creek: birch bark, sawn log ends, whole fern fronds, crowns against the sky).
2. **Don't break the finds.** Finds are baked in the forest's light, and their stub decals sample the ground. So keep the sun, sky and world light, and either re-run the find chains against the new ground or keep the ground near each find and blend with noise, never with a straight distance gradient.
3. **Trees:**
   - Birch: real bark (no CC0 birch bark exists on Poly Haven or ambientCG; procedural works: chalky white, horizontal lenticels, diamond scars, fissured base; Luke's front-on overcast photo from ~1 m would beat it), crowns (crossed cards are fine), a dark base that is noise-masked and never a straight band, varied diameter and lean, and not too many: a plantation of identical white poles is the first tell.
   - Spruce: at least 3 shapes with closed whorls and hanging branchlets, varied height and lean. No single flat camera-facing card.
4. **Stumps and logs** (the weakest element in W12 round 0):
   - kit stumps are several loose pieces (tubes, end caps, lids): list a kit mesh's pieces before fixing its form, or lids float; joined kit meshes put every face on slot 0, so find log ends and stump tops by shape (normal along the log axis, tops of short cylinders);
   - stump tops are planar saw cuts with rings and checks, with no centre peg, no pie-crust or lampshade pleats, no fin root flares, never a plain flat-topped cylinder;
   - log ends show end grain with correct normals (no black faceted caps, no bark on the end);
   - logs sit sunk 10-20 % into litter, not on bare slabs;
   - branch stubs are tapered and broken;
   - moss is a matte, displaced shell.
5. **Cover** (the biggest single gain in W12, wide views 3 -> 5: "you now hunt through cover"): density-mapped fern and bilberry drifts (50-80 % in patches) with paths and gaps, ferns gathering along logs, late-October tints, repeated fern domes broken up by scale and rotation; dead bracken as fronds, never hairy blobs. Needles lie 90 % flat and scatter singly (no starbursts, no black hairs floating on flat ground). Check every find with first-hit rays from every viewpoint; never put a plant on a find or over the pick log. Write the result into the find's scene.v2 entry: `visibility` and `visibility_check` (per view: clear of 60 cap-top points, px wide, distance; `open_from`; `best_view`; the rule used). EngineLab builds a ground find's close view from the `best_view` side, so a wrong best_view gives a blocked or clipping close-up (W13).
6. **Ground near finds:** sharp at the closest camera distance (check texel density near cameras: near ground softer than far ground is a tell). The phone has no depth of field, so blur is never the fix. When the ground gets sharper, a find's old decal becomes the loudest tell: move its contact (darkening, litter) into the patch.
7. **Water and banks:** a mud, root and stone material, triplanar and broken up; water that reads as water (not black, not a flat strip): still failing at W13.
8. **Background:** a photo strip ring 30 m+ out, hazed toward the app fog. In W12 it was the best-scoring part (5/10).

## Judging every flown view
- **See-through test, on every export (part of the clipping survey):** the app culls back faces on every baked material (RealityKit's default `faceCulling .back`), so an open rim, an inward face, a gap under a lid or a one-sided card shows what is behind it, down to "the bottom of the map". Run `Art/engine/alder_creek/tools/seethrough_test.py` (Blender, headless; reads the exported USDZs and the scene json, so it works for any stand: `--dir --json --out --tag`). It casts a 256 x 512 portrait grid at fov 60 from the app's own cameras (Kit `Rig` / `ForestWorld`: viewpoints at pitch -0.25, 41 samples on every viewpoint glide, the find close poses, every viewpoint -> find glide), plus free look (every eye, all directions). It flags first hits on back faces (solid or card) and rays that pass more than 4 cm under the ground before a front hit. The target is 0 of both on every camera. It writes marked stills of the worst 3 cameras (red = solid back face, orange = card, magenta = under the map). Run the same version before and after.
- Fixes that worked (`tools/noclip.py`):
  - per island, make the winding consistent first, then close every open rim and turn closed islands outward;
  - a foot rim that touches the ground gets a skirt 20 cm below the lowest ground round it, with a 15 % root flare, then a cap;
  - flat pieces (under 4 mm thick) stay open, face up and get a reversed copy;
  - cards, needles and moss shells get a reversed copy of every face;
  - lids are fitted to the body rim using the body's vertices.
  - New faces reuse the texels of the rim they close, so nothing is re-baked.
- Look stills must show what the phone draws: Cycles renders both sides, so add Backfacing -> Transparent to every phone material, or the stills hide every see-through.
- The views: each viewpoint, the midpoint of every glide (eye and aim halfway), and each find's close-up.
- Check every camera for ground clearance (ray-cast, 20 cm or more): a midpoint can land inside the ground.
- Two blind critics in parallel: the wide views, and the find close-up surroundings. Ask for a category per tell: texture vs form, clipping, stumps, trees, foliage, background, seams.
- Before/after sheets at the same cameras. Log the scores per round.

## Scores
W12 round 0 median 3/10 (background + haze best, 5); rounds 1-2 wide views 5. W13 merged Simulator views: viewpoints 4, close-ups 3 (target 7; realism is logged, not gated). Luke 6 Nov: "good enough to ... start the progression for the beta".
Open tells after W13 (next round's list): flat-topped cylinder stumps, bark on a log end, hairy bracken blobs, the stream not reading as water, floating black needles, bright fork strips on birch crowns (suspect a missing UV or stretched white texel).

## Lessons (newest last; W12-W13 folded into the recipe on 6 Nov, W27)
- 2026-11-05 (W12): new tree crowns alone barely moved the score; stumps, logs, cover and banks cost the most. Fix those first.
- 2026-11-05 (W12): a midpoint camera between a viewpoint and a close-up sat inside the ground in both before and after stills: ray-cast every judged camera (20 cm+ clear).
- 2026-11-06 (no-clip, Luke on the phone: "clipping in the stumps, where you can see through the map and you can see the bottom"): every W12 still passed because Cycles draws back faces and the app does not. Causes: the pick log's end cap a closed slab with mixed winding (a separate file: check every USDZ the app loads), three lidded stump bodies and 6,930 W6 stump faces facing inward, stump lids as rings inside an open body rim, every card one-sided. Ground and trunks were fine.
- 2026-11-06 (no-clip): a two-sided face is a reversed twin on the same points; a BVH returns either at the same distance, so the test treats twins and coplanar front faces as drawn. W12 r2 stump rims carry a degenerate edge that splits the rim loop: match lids by the body's vertices near the lid plane; recalc/outward on a flat island, or capping its outer rim, flipped lids face down.
- 2026-11-06 (no-clip r3): Cycles' culling emulation (Backfacing -> transparent) passes through a coincident twin pair and shows what lies under it (a stump lid rendered as the cap below it); the phone draws the front face. For look stills only, move each twin copy 0.5 mm along its own normal (`split_twins` in `noclip.py`). Judge look changes with `tools/noclip_audit.py` (look-camera pixels landing on faces the fix added), not still diffs: two-sided cards change every still on purpose. A rim already covered by a lid or moss shell is closed by a cone sunk into the body, so cap and cover are never near-coplanar.

## Research 13 Dec 2026 (card W908; from the art board's research/RESEARCH-FOREST-REALISM-1213.md, sections 7 and 8; none of this is built or tested here yet)
- Far trees past about 20 m become flat pictures of full-detail trees. Spend the saved triangles on root flares with surface roots, litter heaped into the trunk join, and 3D litter within about 1.5 m of the finds (logs alone use 16% of the triangles today). Unverified: whether flat far-tree pictures hold up under free-look (test the free-look views, research E7). Source: research s1 avenue 3, s7; dev.epicgames.com impostor-baker docs; docs.unity.com SpeedTree LOD.
- Use cone-shaped crown normals for the bake only (never on the phone mesh). Community advice, untested here (research E3). Source: research s7; forums.unrealengine.com/t/spherical-normals-for-trees-blender/98732.
- Build crowns from whole folded branch sprays cut from real 3D needles, not crossed small sprays. Source: research s7; gamesartist.co.uk/forests-of-valencia/.
- If cards must be thinned, scale both sides evenly and by no more than about 1.25-1.5x. Source: research s7.

## Golden stand (V72/V73): D1S1 old growth, scored per complaint (log: board tasks/GOLDEN-STAND-LOG.md)
Scores are worst / median over v0, v1, v2 and the three glide midpoints; complaints are crown gaps, missing branches, bark, floor, background.
- 2026-11-06 r0 -> r1 (worked): crowns median 3 -> 4, branches 2 -> 3, floor 3 -> 4. What did it: (a) full-crown procedural trees per species (Douglas-fir long clear bole + drooping limbs + extra leaders; hemlock drooping leader and slender low limbs; redcedar buttress + J-limbs + spike top; dead lower limbs and stubs on all), LOD by distance from the nearest camera or glide (full within 9 m, simple to 20 m, card trunks beyond); (b) needle litter from Poly Haven forrest_ground_03 (CC0, Rob Tuytel), the critic's "most photographic element"; (c) moss cushions and hummocks plus twigs, cones and bark flakes near the cameras; (d) a far wall of the new trees' own crown renders in 3 fog-faded layers, repeating 2x instead of 6x (background median held at 5, the strongest part).
- 2026-11-06 r1 (failed): worst crowns and branches fell 3 -> 1 and 2 -> 1. One young hemlock right at the v0 camera exported its near-LOD sprays as flat untextured green quads (texture or UVs lost on the way to USDZ) filling 70% of the frame. Rule: keep spray geometry 2.5 m+ from every viewpoint and 1.5 m+ from every glide path, and check a near-LOD spray in the exported USDZ, not only in Blender.
- 2026-11-06 r1 (failed): bark from Luke's photos with the photos' colour thrown away (pattern only, colours estimated) read as lilac camouflage on Douglas-fir and white-pink birch on cedar and hemlock; bark median 3.5 -> 3. Keep the photo albedo's own colour (Douglas-fir ridges about #3b322c, furrows #1a1512; redcedar strips about #6e5e50), bake furrow relief into the light, and break vertical repeats.
- 2026-11-06 r1 (failed): moss from Luke's D9B79A1D spread over a 1 m repeat to hide its small tile blurred the shoots into felt or lawn. Use a 0.25-0.4 m repeat plus rotation/blending against the repeat, and tufts near the cameras.
- 2026-11-06 r1: understory trees still read as "sprays on poles" (straight untapered limbs, no branchlets, no collars). Full crowns on the big trees did not fix the small ones near the cameras, which the critic sees most.
- Sources this round: Luke's PNW photos 9FB80808, A8F7CBA9, 1CC3385D, D9B79A1D, F26C990B (own photos; F26C990B and 730DFAB5 are a standing Douglas-fir, not a log); Poly Haven forrest_ground_03 (CC0); ambientCG Bark016, TreeEnd002/005 (CC0, alternatives); critic references from Wikimedia Commons, US federal public domain (USFS, NPS, USFWS), not CC0 in name. CC0 tree models: Poly Haven's fir/pine are 0.4-17 M triangles and not our species; ambientCG has none.
- 2026-11-07 r1 -> r2 (worked): worst scores rose on every complaint (crowns 1 -> 3, branches 1 -> 3, floor 3 -> 4, background 4 -> 5); all six wide views now 4 overall. What did it: near spray cards back to true scale (0.6-0.9 m) plus a keep-out (sprays 2.5 m from cameras, 1.5 m from glides); tapered, drooping limbs with branchlets and collars in their own grey-brown bark; five 130-174 cm Douglas-firs within 6-15 m of every view.
- 2026-11-07 r2 (root cause, r1 failure): the "untextured" near sprays were not an export fault. The triangle-budget thinning loop scaled card length by sqrt(f) and clusters by 2x, stretching a 0.5 x 1 m atlas cell up to 6x. When thinning to a budget, drop branchlets and limbs; never grow cards more than about 1.25x.
- 2026-11-07 r2 (failed / flat): medians did not move (crowns 4 -> 3, bark 3 for three rounds). Bark coloured from the photo albedo read near-black (sRGB 20-35) under the baked unlit look, with mirrored tiling making Rorschach faces; the r1 critic asked for dark hex targets and the r2 critic for sRGB 90-115. Lesson: don't chase a critic's hex numbers; match exposure by measuring our render against Luke's photo at the same framing, and never mirror bark tiles. Procedural needle atlases at 1-2 m read as "painterly brush cards"; the critic wants photo-like sprays, many small (0.3-0.6 m) cards per twig in layers, and an understory layer filling the 5-15 m band at 10-40 m.
- 2026-11-07 r2: rotated and flipped moss copies at 0.3 m plus 1.5-2.5 cm shoot cards still read as a fur strip with hard edges; blend moss edges over 20-40 cm and use a second texture scale. Sparse evenly spaced fern rosettes read as yucca; the reference (Luke 6FBF6727) shows overlapping drifts.
- 2026-11-07 r2 (process): two fix agents editing the generator in parallel need separate files; the materials agent's sandbox stills mixed the tree agent's half-finished atlas, so judge only the integrated build.
- 2026-11-07 r2 -> r3 (worked, the approach change): medians crowns 3 -> 5, branches 3 -> 4.5, bark 3 -> 5, background 5 -> 6. What did it: (a) bark from CC0 photogrammetry scans with real relief instead of tiles cut from phone photos (Poly Haven bark_willow_02 stretched 3:1 for Douglas-fir, metasequoia_bark for redcedar, both by Charlotte Baglioni; ambientCG Bark014 for hemlock), never mirrored, whole-tile wraps with a random offset per tree, real 10 cm furrows only on the 4 nearest big trunks; (b) exposure measured in the stand's own still against Luke's photos, not in a lineup (stand trunks read 1.2-1.4x brighter than the lineup); (c) sprays cut from photographed twigs (Poly Haven fir_sapling_medium twig maps, Rob Tuytel; ambientCG LeafSet019 for scale-leaf cedar), near cards 0.38-0.6 m; (d) an understory hemlock layer (47 trees, 3-15 m tall, 10-40 m out) to fill the empty top band; (e) fern drifts from Luke's frond in 5 live + 1 dead variants on about 42% of the ground.
- 2026-11-07 r3 (lesson): when a complaint is flat for two rounds, change the source, not the parameters. Three rounds of hex-target tuning never moved bark; one switch to scanned CC0 bark moved it 2 points.
- 2026-11-07 r3 (failed / still open): floor median 4 for the third round (texture slabs with hard edges, cutout plants with magenta alpha fringes, toy tube logs and spike stumps, grey-mauve duff). Trunk-base moss collars with open tops failed see-through 3 passes in a row and were switched off: build them as closed solids. Bark now overshoots pale (critic: about 1.8x the contrast of Luke's foggy 6FBF6727); the willow scan is not Douglas-fir bark. Luke's own crown photos had no sprays clean enough to cut against the sky.
- 2026-11-07 r3 (look): the look auto-gains every frame to a fixed brightness, so raising floor albedo darkened every trunk 31%. Pin the gain (the integrator pinned r2's 7.023) before calibrating any one material.
- 2026-11-07 r3 -> r4 (failed): overall fell from 5,4,4,5,5,4 to 4,4,4,4,4,3. Closed moss shells round trunk bases (built closed so see-through passes) read as faceted green sleeves with hard top edges in every wide view: bark median 5 -> 4, worst 4 -> 2. Put base moss in the bark material instead (AO x upward normal x noise, ragged edge climbing one side), never as a separate sleeve.
- 2026-11-07 r4 (failed): the floor approach change (hummock relief, CC0 scanned stumps and logs from Poly Haven, 3D redwood sorrel) did not move the floor median (4 for the fourth round). The critic's reason: one tiled teal moss carpet draped over everything. Luke's floor (6FBF6727, 0A83736A, 9FB80808) is fern drifts over brown needle litter, with moss only on logs, stumps, flares and mound tops. Moss coverage, not moss detail, was the problem; scans placed into a wrong-coverage floor don't help. Scanned models need triplanar mapping or a re-unwrap after decimation (a stump showed broken pink faces).
- 2026-11-07 r4 (worked, small): tapering limbs and cutting bare tips back held branches at 4.5; 25 sub-canopy trees and 13 veteran trunks held crowns at 5 with no triangle increase (paid for by simplifying trunks past 42 m).
- 2026-11-07 r4 (process): a whole-stand round now takes about 3.5 h with 3 parallel fix agents, and agents wait on the shared Blender lock for up to 100 min. When a change can be judged at one element, judge it on a small bench scene at the stand's own camera and light first; rebuild the whole stand only with elements that already beat their previous score.

### Round 5 (7 Nov 13:30): element benches
- Worked: brown needle litter as the default floor with moss only near logs, stumps, root flares and mound tops (36% within 15 m) beat the all-moss carpet at the bench (critic 3.8 vs 3.0), though the whole floor still scores 4. Source: Poly Haven forrest_ground_03 (CC0) + Luke's D9B79A1D moss.
- Worked: base moss painted into each trunk's own bark texture instead of closed moss shells. Bark worst 2 -> 3, median 4 -> 5; first 6 on bark. Redcedar on Poly Haven japanese_cedar_bark (C. Baglioni, CC0) with grey weathering; hemlock ambientCG Bark014 at half brightness.
- Failed or flat: dead-branch stubs 8-38 cm are invisible at stand cameras (15-55 cm still subtle); the branch bench tied r3 at 4, so it was not integrated. Root flares 1.6-2.2x still read as posts to the critic: flare needs surface roots and litter piled into the join. Moss as a ground texture reads as turf with hard edges at any colour: it needs geometry and a 20-40 cm noisy feather. Ferns as one model in even drifts read as a grid; Luke's stands are a continuous carpet.
- Process: an element bench = the whole stand in a sandbox rendering only the six cameras (a cut-out changes the random draws and the 12-degree sun's 200 m shadows). ~10 min per pass. Pin shared files to a commit, not HEAD, when two benches run at once. Lock waits were about a third of each bench's time.
- Watch disk: a full disk killed a bake mid-round. Each repo worktree is ~6 GB; remove worktrees as soon as their branch is pushed.

### Round 6 (7 Nov 23:30): geometry benches, two critics
- Worked: a clumped sword-fern carpet (288 plants in 73 clumps of 3-8, added per view until measured cover reaches ~0.6) lifted the floor median 4 -> 5-5.5, its first move in five rounds; still flagged: one size, one bright yellow-green, orange dead-frond stars. Poly Haven fern_02 (CC0) + Luke's frond.
- Worked: Douglas-fir bark lilac-grey #4f4843 -> brown-grey #443f38 with cross-crack cork blocks killed the "ponderosa pink" tell; bark worst 3 -> 4-5, median 5 -> 6. Hemlock on Poly Haven bark_brown_02 (CC0).
- Worked: ground every log and debris piece slice by slice (lower only) instead of one rigid sink; find an unknown floating prop by ray-probing the previous build at its pixels, then hide the piece hit.
- Failed: moss tufts 2-3.6 cm do not read at 1200x900; flat tiled moss stays the top floor tell (cost up to 2.0). A 12-15% lichen tint in furrows does not read either. Turning surface roots off removed the pale lumps but brought back "no root flare": make the flare smooth base geometry, not separate roots.
- Plateau: four canopy passes of spray-texture and card tweaks scored 3.39-4.33 against r5's 3.67 (bench noise ~0.6); none beat r5. Crowns and branches need geometry: a closed dark canopy lid overhead, sprays on every twig (delete foliage-less twigs), real sapling meshes; floor moss as geometry.
- Process: pin each bench sandbox to the round's base files (the previous round's tree/bark/floor files), not the latest committed ones, or another bench's pass leaks in (+180k triangles, a striped moss skirt) and passes stop being comparable. Every export/USD step must take its paths from the sandbox: by default it derives them from the script's own folder and writes into the live bake and EngineLab.
- Process: bench critics vary ~0.6-0.7 on the same image; require a verified pass (an adversarial checker who tries to refute the gain) before integrating. One Blender chain per lock call, never a lock call inside a locked chain (attempt 1 lost 2.75 h to a nested-lock deadlock).

## W57 yard art (7 Nov 2026, mini)

### W57 outdoor yard art: lessons (7 Nov 2026)

Card W57 (V5 board): outdoor beds and yard art. 12 bench elements, 6-7 rounds each, all scored by blind critics against a target of 7. **No element reached 7.** The best median was 5 (fences r4). From round 4 or 5 onward the whole run was stalled by a lock deadlock (see Process), so most of the later fixes were never rendered. Every score below is a critic median, never a self-grade.

### Score histories (critic median per round; "-" = no render, so not scored)

| Element | r1 | r2 | r3 | r4 | r5 | r6 | Best |
|---|---|---|---|---|---|---|---|
| fences | 3.5 | 4 | 4 | 4 (r4 frames: 4/5/5) | 4 (r4 re-scored) | - | 5 median at r4 |
| bed_manure | 2.5 | 3.5 | 4.5 | 4.5 (r3 re-scored) | - | - | 4.5 |
| bed_straw | 3 | 3 | 3.5 | 3.5 | 4 | 4 (r5 re-scored) | 4 |
| bed_shiitake_logs | 3.5 | 3 | 4 | 4 | 3.5 | 3.5 | 4 |
| bed_woodchip | 3 | 2.5 | 4 | 3 (r4a) | 3.5 | 3 | 4 |
| outbuilding_exterior | 3.5 | 4 | 4 | 3.5 | 3.5 | 4 | 4 (eye 5) |
| paths | 3 | 3 | 3.5 | 4 (r3 re-scored) | - | - | 4 |
| bed_compost | 3.5 | 3.5 | 3.5 | - | - | - | 3.5 |
| compost_pit | 3 | 3.5 | 3.5 | - | - | - | 3.5 |
| farm_stand_stall | 3 | 3.5 | 3.5 | - | - | - | 3.5 |
| storage_basket | 4.5 | 3.5 | 4 | - | - | - | 4.5 (r1) |
| yard_overview_camera | 3 | 3 | 3 | 3 | - | 3 | 3 |
| Whole yard (W57 integration) | - | - | - | - | | | never rendered |

### What raised scores (before -> after)

1. **Close the bench with a real yard edge.** This was the biggest single cap. In r1-r2 every element had a grey tiled "far sheet", a flat beige gradient sky and an empty plain, so the background scored 2. Under the cap rule (overall = worst region + 1) that held everything at 3, however good the subject was. Adding a split-rail fence, a scanned fir treeline (Poly Haven fir_tree_01) and an HDRI sky (kloofendal_48d_partly_cloudy_puresky) raised the fences from 3.5 to 4-5, the outbuilding eye view from 4 to 5 and the woodchip background from 2 to 4. **Rule: fix the weakest region first. A better subject cannot lift a frame that its background caps.**
2. **Remove the stale W44 footprint decals** (dark rectangles, a black triangle pit, painted path outlines). These cost 1-1.5 points on every overview in r1. Hide everything in the shared ground that the element does not own.
3. **Scanned materials beat procedural ones every time:**
   - Oak-scan lean logs were "the best part of the frame" (shiitake r3).
   - A dark compost/mud scan took the compost_pit heap region from 2 to 5 (r1 -> r2).
   - Desaturated grey weathered wood took the fence wood from a "pinky red-brown" tell (r1) to "colour is now right" (r2).
   - Weathered-plank scans made the bed boards the best-rated part of the manure and compost beds.
4. **Dense grass blades scattered near the camera, on the whole visible ground.** The woodchip r4a foreground grass scored 5-6 ("would pass a glance"), and so did the fences r4 lawn. It failed when blades grew only in a radius around the element: woodchip r3 showed a visible oval with a flat painted plane outside it.
5. **Tighter framing.** A 35-50 mm lens about 2.5-4 m away, with the subject filling 50-70% of the frame. This took the straw eye view from 3 to 4. Empty lawn or sky filling half the frame was a recurring 0.5-1.5 point tell.
6. **Surface volume on fills.**
   - Manure: a heap crowned 10-25 cm above the boards, straw in mats rather than loose sticks, and clods sunk 30-50%. The fill region went from 4 to 6 (r1 -> r3).
   - Straw: strands lying flat and crossing the board edge. The straw fill was the top region at 6 (r5).

### What failed (keep out of the next run)

1. **Procedural log cylinders.** Every shiitake log came out the same diameter and perfectly straight, with flat pale cut ends that all carried the same crack texture. That stayed the top tell for 4 rounds while bark and moss tweaks went nowhere. Switch to scanned logs or stumps (ph_tree_stump_01, acg_Logs001) early. The planned switch never rendered.
2. **Wax dabs and spots as an even scatter.** They read as polka dots and also landed on posts and sawbucks, which are never inoculated. Place them in offset drilled rows on inoculated logs only. Spacing is still unsourced, so check it with ecm-expert.
3. **A colour regression nobody caught.** The woodchip r4a chips turned saturated red-orange ("glowing confetti") through a contrast/gain node, and the median fell from 4 to 3. The ledger's colour check had read the colours from the ledger itself, not from the material (`bh.material_hexes()`). Always measure colours from the built material after each change.
4. **Low-poly cone trees and flat branch cards** (fences r3, outbuilding, yard camera):
   - Alpha-blend sorting showed as grey rectangles through fog.
   - Sky leaked through a canopy gap.
   - White pole birches had no crowns.
   - Use alpha clip/hashed or a scanned fir, and close sky gaps.
5. **Hair-like grass.** Uniform straight slivers casting hard parallel shadow stripes (farm stand r3, -2), and lone blades evenly spaced on bare dirt, like a plug tray. Grass needs clumps of 15-40 blades, curved blades, 10-15% dry blades and translucency.
6. **Flat decals for anything with volume:**
   - chip spill rectangles
   - smeared chip-aisle edge ribbons
   - soil aprons with cut-out edges
   - bare-soil smudges
   - a sack drawn as a single sheet

   They read at once. Build these as scattered geometry with noise-feathered 20-40 cm edges.
7. **Lighting that contradicts the air.**
   - A low hard sun (about 20 degrees) under a flat milky fog gave near-black, too-long shadows in a hazy frame.
   - A tower-shaped shadow from an off-screen caster sat in the overview for 4 rounds (shiitake, straw, stall), costing 1.5-2 points each time.
   - Pick one sun, keep every shadow traceable to a visible object, and use height-falloff mist rather than a flat wash.
8. **Weak references.** The compost reference was a plastic bin, the manure reference a field heap, the fence reference a dark close-up, and the yard-camera reference a straw-bale garden. Critics said they could not calibrate. Source a matching reference before round 1.

### Process failures (they cost more than any art tell)

- **Double-lock deadlock.** A run script wrapped in `lock.zsh run` called `bench.zsh`, which takes the same lock again, so the job waited on itself from 13:33. Every builder lost rounds 4-7. A second builder queued the same mistake (bed_manure r5, pid 28042) before spotting it.
  - Never wrap a script that already calls `bench.zsh`.
  - `FGC_WAIT` is in **minutes**, so 300 means 5 hours.
  - The lasting fix is a re-entrant lock: a job whose parent holds the lock passes through.
- **Untested code stacked up.** Three rounds of unrendered changes per element meant nothing could be compared. Critics given missing files scored 0 as a placeholder. Those zeros must never feed the plateau or "change approach" rule.
- **Shared, uncommitted `bench.py`.** Many builders' uncommitted edits shared one file and one worktree, which blocked `git pull --rebase` and mixed one builder's edit into another's commit (12ee034c). Next time give each builder its own bench copy or branch.

### Sources used (all data only, each with SOURCES.md under exports/yard_w57/sources/)

- **Poly Haven (CC0):**
  - grass_medium_01, dandelion_01, leafy_grass, fir_tree_01, forest_floor
  - kloofendal_48d_partly_cloudy_puresky, kloofendal_28d_misty_puresky
  - brown_mud_02, farm_soil, bark_brown_02 (Rob Tuytel), ph_tree_stump_01
  - weathered planks, old_planks_02, weathered_brown_planks, lichen_rock
- **ambientCG (CC0):**
  - Grass004, Ground048 (Lennart Demes)
  - Logs001, ThatchedRoof001A, Moss002, TreeEnd004
- **Look references:**
  - Manure_heap_and_straw_bales by Ian Capper (CC BY-SA 2.0)
  - USVI woven laundry basket (public domain, Wikimedia Commons)

### Sheets

The final bench pair next to the reference for each element, plus the latest whole-yard frames, are in `exports/yard_w57/sheets/` (bench_<element>.jpg, r2_yard_<view>.jpg).

### W63 field textures from Luke's field clips (8 Nov 2026)


Source: six of Luke's field clips of pine, grass and rock, turned into six tiling texture sets, then benched blind on the golden D1S1 floor (3 passes) and the W57 yard ground (3 passes). Result: no win in any pass.

- **Making the sets from video frames.** Picking the sharpest frame per crop box (Laplacian variance) gave usable 250-900 px patches from 1080x1920 H.264. All six tile cleanly (edge scores 0.74-1.28).
- **Continuation-blend tiling.** Cross-fade the real texture just past the patch edge over the opposite edge. No seams, no repeated centre.
- **Checking species before labelling.** The 1566 bark (fine round scales) does not match the plated pine in 1570, so the pine set came from 1570 and 1566 was put on hold. That avoided wrong-species bark.
- **Writing V41 limits into the set table up front** (pine bark only on pine, no grass under closed canopy, no rock without a source). It stopped the critics' "add granite" tells from turning into unsourced rocks on D1S1.
- **Adversarial re-check of every "better" score.** It refuted the yard's 4.0 vs 3.33 and 4.0 vs 3.67, which were colour and haze changes, not realism.

## What failed
- **A photo texture swapped onto the floor did not beat a hand-tuned procedural one** (golden 3.63 / 3.5 / 3.5 vs 4.0). The old floor had depth and needle silhouettes. The photo litter is flat, so it reads as a printed decal at phone size.
- **Patch width was hard to land.** At 0.40 m the pieces were 3-5x too big (mulch). At 0.12 m they were too fine and became sand-like noise from mid-frame. Next try: 0.25-0.30 m, judged at phone size, not at 2x.
- **Painted relief and dapple.** Fake shading (relief 0.55, bump 1.2 mm) did not give contact. The painted dapple multiply read as dirt stains. Relief has to be displacement or 3D scatter, and dapple has to come from the light.
- **Brightness matching by gain alone.** g45 was too dark and chocolate. g85 lost contrast. The reference has near-black gaps and pale grey twigs, so the value RANGE needs widening, not just the mean.
- **Moss-litter edges.** A coarse mask gave a sawtooth edge (p2). A soft band fixed that, but the tiled moss carpet stayed the top floor tell, and texture cannot fix it.
- **The low November sun.** De-lighting removes broad shading but leaves sun shadows baked into the bark cracks (worst on pine_bark_lichen). Use colour mode "detail" on science-coloured surfaces.
- **Video-frame resolution.** granite_rock is only 250 px and soft. Use it as a detail layer at about 0.25 m, not at its true ~0.09 m.

## Rules for next time
1. Bench a texture set in the stand it belongs to. Norway sets belong in Norway stands (W66), not as stand-ins on Oregon D1S1.
2. Texture is the last 10%. Get geometry (needles, twigs, moss as geometry, rocks, leaves) and light right first, because every critic ranked those above surface texture.
3. Judge at phone size. Gains that only show at 2x crops did not move the score.
4. Two flat passes means change approach. All three golden passes stayed at 3.5-3.6. A fourth texture-only pass would have been wasted.

- 8 Nov 2026 (W66, 27 Oregon stands in one night): lessons in .claude/skills/forest-dressing/references/LESSONS-W66.md. Short version: build a kit before its first stand; check "never in the open" during the build, not after; card foliage seen from behind fails see-through; the app passes 4 GB at 27 bundled stands, so load on demand.

### W57 yard run 2 (8 Nov 2026)


Card W57 (V5 board), run 2. Bench renders are timestamped Sun 8 Nov 05:49-07:58 and the whole-yard round 08:04-08:28. Goal: every bed kind and the stall at 7+ in a blind critic at both cameras (W54 bird's-eye overview and eye level). **Not passed. No element reached 7.** Best median: cottage_exterior 5. Every bed and the stall stayed at 4-4.5. Yard round 1: worst 3, median 4. Yard round 2 never ran (disk under 30 GB). Scores are blind-critic numbers, never self-grades.

### Score histories, run 2 (worst / median)

| Element | r1 | r2 | Change vs run 1 best median |
|---|---|---|---|
| cottage_exterior (new in run 2) | 4 / 4 | 4 / 5 | new |
| bed_shiitake_logs | 4 / 4 | 4 / 4.5 | +0.5 |
| bed_straw | 4 / 4 | 4 / 4.5 | +0.5 |
| outbuilding_exterior | 3 / 4 | 4 / 4.5 | +0.5 |
| bed_woodchip | 3 / 3.5 | 3 / 4 | 0 |
| bed_manure | 3 / 4 | 3 / 4 | -0.5 |
| bed_compost | 3 / 4 | 4 / 4 | +0.5 |
| compost_pit | 4 / 4 | 3 / 4 | +0.5 |
| paths | 3 / 3 | 4 / 4 | 0 |
| fences | 3 / 4 | 3 / 4 | -1 (run 1 had a 5) |
| farm_stand_stall | 4 / 4 | 4 / 4 | +0.5 |
| storage_basket | 4 / 4 | 4 / 4 | -0.5 |
| Whole yard | 3 / 4 | not run | first whole-yard render ever |

Run 2 fixed the process and got every element rendered twice, but the art plateaued at 4. **Two rounds of fixes from critic tells move a score by about half a point. Seven needs a different approach, not more fix rounds.**

### What worked (keep)

1. **One chain per element under one lock.** Every bench produced r1 and r2 (run 1 lost rounds 4-7 to the nested-lock deadlock). Bench chains took 87-266 s each.
2. **Scanned trees, scanned lawn and an HDRI sky on the bench.** The bench frames (sheets2/bench_*.jpg) look clearly better than the yard frames: real fir crowns, sunlit grass, readable shadows.
3. **Scanned logs on the shiitake bed.** The log stack is now varied in diameter with real bark (the run-1 "identical cylinders" tell is gone). Still capped at 4.5 by the cut ends (all the same pale disc) and the even white wax dots.
4. **Straw fill and the manure heap crown** stay the best fills (straw 4.5).
5. **Cottage porch with real deck boards, pots, boots and a basket** gave the only 5.

### What failed (do not repeat)

1. **The W54 overview leaves the farm tiny.** At the W54 bird's-eye angle on a 1206 x 2622 portrait screen, the whole farm fills about a quarter of the frame. The lower half is empty, evenly mottled lawn with a faint mow-stripe pattern. Critics mark that lawn down on every overview (2-3 in run 1, still the cap in run 2). This is a layout problem, not a texture problem: the farm-game reference reads because the farm fills the screen, with paths, beds and decorations reaching the edges. Our yard is a small cluster in a big field.
2. **Bench far edge: a flat green plane meets the sky** behind the treeline in every eye view (manure, compost, stall, paths). One straight horizon line of bare lawn under thin trunks says "CG" at once.
3. **Flat leaf and chip decals on the ground** (paths, the margins round the beds, the garden floor). They read as dark paper triangles, worst in the yard's garden stop. Run 1 lesson 6 was to build volume, not decals. It was repeated.
4. **Hard-edged turf patches round the beds** (green rectangles with cut edges on bare soil: manure and compost overview crops).
5. **References still do not match the subject.** The stall reference is a Dutch fruit kiosk with a printed banner, the compost reference a black plastic bin, the manure reference a field heap, and the woodchip reference a macro of one mushroom. Critics cannot calibrate against these. This was run-1 lesson 8, and it was not done.
6. **Stall item slots do not read.** The price and count tags are too small to read at eye level and invisible at the overview. No empty slot or locked slot can be told apart. The V77 stall layout idea (slots showing count and price, one empty, one locked) is not visible yet.
7. **Toy props in the yard:** a plain two-plank brown signpost at the path-out stop, green moss blobs on the cottage roof, black window panes, sacks shaped like smooth blobs, red-capped mushrooms in the woodchip bed that look like toadstool toys.
8. **Misty trunk wall.** At eye level the yard background is the same grey-green trunk card repeated under flat fog. It looks like a backdrop, not a Pacific Northwest forest edge (no understory, no sword ferns, no salal, no depth).

### Run 3: the highest-value changes (most value first)

1. **Re-plan the layout for the overview before touching textures.** Pull the farm together and fill the W54 frame: beds, stall, compost pit, shed and cottage linked by paths, with yard dressing (woodpile, wheelbarrow, log rounds, tool rack, crates, potted plants, flower edging) so no large patch of plain lawn is left. Check the fill on paper first (frame fraction per area). Target: the yard fills 70% or more of the overview, and no empty lawn tile is larger than one bed.
2. **One forest edge built once, used by bench and yard alike:** a scanned understory band (sword fern, salal, Oregon grape, a nurse log, mossy stumps) in front of the fir trunks, with height mist. It replaces the green-plane horizon and the trunk wall. It lifts the cap region on every element at once.
3. **Ground as volume, not decals:** scattered chip and leaf geometry with noise-feathered edges, and turf that blends into soil over 20-40 cm. Delete every flat leaf and chip decal.
4. **Swap the toy props** (signpost, roof moss, windows, sacks, red mushrooms) for scanned or properly modelled ones. Make the stall tags readable wood-and-paper labels at 2x the current size, per refs/wood-paper tokens, with a visible empty slot and a locked slot.
5. **Source matching references before r1:** a wooden roadside mushroom stand, a pallet compost bay, a raised manure bed in a garden, a woodchip wine-cap bed. Without them the critic cannot score above "CG at first glance".

### Sheets

`exports/yard_w57/sheets2/`: `bench_<element>_r2.jpg` (overview, overview crop, eye, eye vs reference for each element's newest round) and the whole yard `yard_r1_overview_and_stops.jpg` and `yard_r1_viewpoints.jpg`.

### W68 showcase pin D1, rounds 1-4 (8 Nov 2026)

These lessons are for the **forest-dressing** and **blender-to-phone** skills.

The run: pin D1 Forest road 1507 (D1S1 old growth, D1S2 new growth, D1S3 plantation), 9 phone stills a round, two blind critics, lower score counts. After 4 rounds: worst element 2, overall min 3, median 3 (r1 2/3, r2 3/4, r3 3/4, r4 3/3). The target was 8 with a floor of 7, so it was not met.

## Forest dressing (how stands look)

1. **(8 Nov 2026) Tidy-up rounds do not move a score that is held down by one big tell.**
   - r2-r4 changed light, moss share, dead-frond colour, litter contrast and lid density.
   - The median stayed at 3-4 because every still still showed leafy crown cards and streaky bark.
   - Fix the costliest tell named on all 9 stills first, even when it means rebuilding an asset. Leave the cheap ones for later.
2. **(8 Nov 2026) After two flat rounds, change the asset, not its numbers.**
   - The rule was in the readback, but r3 and r4 still tuned settings on the same crown cards.
   - The crown card shapes were never redrawn in 4 rounds.
   - The next round should start with new needle-spray cards: flat fine fans with 2-4 cm needles, no lobed outline.
3. **(8 Nov 2026) Check that a fix reaches every object it is meant for.**
   - The r4 true-size bark fix was written for the generator's trunks.
   - The near trunks in D1S2 and D1S3 come from another tree builder, so they kept the orange zigzag streaks. Bark stayed at 2.
   - Before scoring, open one crop of each trunk type and confirm the change shows.
4. **(8 Nov 2026) The golden floor and bark carry over to other kinds; the golden trees do not.**
   - Giving D1S2 and D1S3 the golden r6 ground (r2) lifted the floor to 3-4.
   - Crowns, branches and bark in those stands still score 2-3, because the tree models are the old card firs.
   - Young and plantation stands need their own full conifer models, with crowns down to the ground and dead lower limbs.
5. **(8 Nov 2026) A softer overcast light fixes blown crowns but cannot hide the crown shape.**
   - The 34° soft light (r4) stopped the yellow blow-out, and critics then named the leafy card outline instead.
   - Light is a multiplier, not a fix. Measured target: the top third of the frame no darker than the floor, sky gaps 0.03-0.12 (MEASURES).
6. **(8 Nov 2026) Flat moss still reads as astroturf after tufts and softer edges.**
   - Moss needs height: 1-3 cm cushions that fade into the litter over 20-40 cm, and about 25 % less saturation.
   - Keep it on logs, roots and mounds. On open duff ground, Luke's photos measure only 0-2 % moss cover.
7. **(8 Nov 2026) Thin sticks and shards read as lines, not wood.**
   - Turned off in r2 (black and white lines).
   - Critics still flag paper-thin ribbons and floating cards. Debris needs real thickness, contact shadow and partial burial, or it should be left out.
8. **(8 Nov 2026) Critics agree on where the problems are, so pixel boxes are worth acting on.**
   - Both critics named the same crowns, bark and moss regions in every round.
   - Their coordinates (on the 736 x 1600 still) point straight at the object to fix.

## Blender to phone (building, checking, shipping)

1. **(8 Nov 2026) One lock chain for all three stands works.**
   - r4 took 49 min, including the lock wait behind a W61b app test. It passed every check and deleted its temporary files.
   - Plan per pin at about 50-60 min of Blender plus the lock wait.
2. **(8 Nov 2026) A colour atlas for logs breaks the 600 MB texture budget in younger stands.**
   - r2 D1S2 was 616 MB.
   - Tiling the photo detail at true size, with the colour carried in the log lightmap (r3), brought it to 587.6 MB with no score loss.
   - Use this mode for every non-golden stand.
3. **(8 Nov 2026) Check free disk between stands, not only at the start of the chain.**
   - Free disk fell from 35 to 22 GB during r4, mostly from another job's Simulator.
   - The chain only checked at the start of each stand, so the last stand ran below 30 GB.
   - Add a mid-stand check, or stop the chain and leave a note.
4. **(8 Nov 2026) Measure the texture budget from scene.json, not the files on disk.**
   - Files on disk (154-162 MB) say nothing about GPU memory (about 588 MB).
   - Report `textures_mb` every round.
5. **(8 Nov 2026) Making far logs whole kept see-through passing.**
   - Dropping single far log pieces opened 129 log ends.
   - Grouping the pieces into whole logs before dropping them gave D1S3 0 solid back hits.
6. **(8 Nov 2026) Keep every kit change behind one switch** (`W68_GF`, `W68_DIRECT`, `W68_R4`, `W68_DEADWOOD`).
   - A failed build can then fall back automatically. The chain did this for golden ground and direct logs.
   - A/B tests (the r3 D1S2 pair) need no code edits.
- Atlas A/B (MacBook yard finding): direct tiled photo textures at true scale + per-element lightmap + smooth shading beat the shared EMIT colour atlas in all 3 blind pairs, by a small margin at phone size.
- Rounds 2-4 tuned light, moss, fronds and clump counts while the two costliest tells (leafy crown card shapes, stretched bark on the younger stands from a second tree builder) were never rebuilt: score flat at median 3-4. Fix the top tell itself before tuning around it.
- (10 Nov 2026, W69) The game's own see-through test (fern cards and other thin surfaces seen from behind, 2% of rays) is stricter than the stand builder's solid-face check. A find can pass the builder and still fail in the app (D2S3: one chanterelle tucked behind a fern card). Run the app's see-through test on new finds before the merge step, and when one stand fails, ship it with its old finds rather than holding the other stands.
- (10 Nov 2026, W73) "In the game" can still mean Simulator-only: big place art (the yard, 188 MB then 346 MB) sits behind a Simulator-only build switch. Before promising that new art reaches the phone, check that switch and say plainly which builds carry the art.
- (10 Nov 2026, W71) Floor regrade: match hue first, then add debris carefully. Pale debris flecks read as frost or snow unless they are warm beige-grey, thin and under ~5 % cover; red-brown litter in shadow drifts mauve. Plantation references are mostly olive moss carpet, so a litter-only regrade moved D1S3 away from them. ~~The Simulator can't show floor colour (grey or black floors from a 31-buffer shader limit)~~ WRONG, corrected 27 Nov 2026 (W102): grey floors were the game, not the Simulator (next lessons). Judge floors from Blender stills against the reference and on the phone. Keep the A/B key hidden from the judge.
- (10 Nov 2026, W74) A full-density place (the 1.07 GB, 7.3 M-triangle yard) loads in ~32 s and holds ~1 GB in the Simulator against ~6 s and ~360 MB for the lighter one. Measure load time and memory at each stop before merging heavy art, and keep the lighter version ready as the fallback.
- (27 Nov 2026, W102) Grey floors were never a Simulator fault: the floor tiles (tile_litter, tile_moss) are colourless in every stand and all the brown lives in the light map, which RealityKit hands to the Baked look as one channel (r8, read through the PBR occlusion slot). Blender reads it in full colour, so every Blender judge saw brown and the game drew grey (D1S1 floor saturation 0.036 in the game). Fix behind the Demo switch "Floor colour (test)": reload the ground_* light maps from the patch USDZ as full-colour raw textures (0.269). Rule: when a Blender still and the game disagree on colour, check each texture's pixel format in the game before blaming the device.
- (27 Nov 2026, W102) With full-colour light, D1S1's blue-grey litter tile times the warm light reads salmon to mauve in places, not clean brown (a quarter of floor pixels have blue above green). The light is right; the tile is not: colour the litter and moss tiles toward brown in art (W255's recolour) before judging full-colour light as the floor's final look.
- (28 Nov 2026, W109g) Old-against-new viewpoint stills for the 20 W109g stands: mean green-channel change 11-35 of 255, smallest on old growth (D3S1 11.1, D6S1 10.9) and burn D2S2 (11.0), which were already darker; largest on plantation D4S3 (35.5). Rule: a mean channel change says "a different picture", not "the right one"; open one still per kind by eye (D3S1 ferny brown-green floor, D2S1 mossy with sword ferns, both as Luke asked).
- (29 Nov 2026, W109h) W109e's plantation recipe (denser second needle layer) changes the standing view as well as the close-up: on D4S3 viewpoint 1 the ground goes from sunlit, pale-brown litter with bright patches to finer, darker needle ground, and the ferns look the same. Rule: when a close-up recipe goes in, put the standing views on Luke's sheet too, not only the close-ups.
- (29 Nov 2026, W109h) A recipe set that moves finds can put one into the standing view. On D4S3 viewpoint 1 a blue knight now shows beside a fern in the new set, where today's set showed none. Rule: when a set moves finds, look at every viewpoint still for finds that newly show (V69: near cover, still a hunt) and list them for Luke.
- (29 Nov 2026, W120, D9S1 burn trees, stills only; mini) Measured time of the card: about 35 min (read 12, script and calibration 10, 4 render passes 10, 4 blind critics in parallel 5, write-up). Fast method for a tree-only look test: load the shipped USDZ and finds and draw them as the game does (`tools/kit_w120/w120_trees.py`, after kit_w105/closeup_find1.py), and swap only the `bark_*` / `cards_spray` meshes. There is no stand rebuild, so ground and finds cannot change; 9-27 s per 1206x2622 still on the mini GPU.
- (29 Nov 2026, W120) Trunk form and burnt bark alone did not move the critic: taper, flare, lean, broken splintered tops, CC0 scan bark with char and scorch, limbs and stubs scored 3 / 3 / 4 against today's 3. Every critic's first tell was the crown from below: limbs fanning out of one point read as parasols or palms, with pale lit branch sticks. Two critics also took Douglas-fir for spruce. Next round: change the crown source (a library conifer model) before touching bark again.
- (29 Nov 2026, W120) To light new geometry live beside baked parts, measure the scale: light today's own bark live and compare its pixels with its baked light map (fog off). It gave k = 1.35-1.68 on top of lightmap_max x 2^exposure / 4, so a guessed match would have been a third too dark.
- (30 Nov 2026, W129, D9S1 burn conifers, stills only; mini) A library conifer fitted onto our own trunks gives real whorled crowns in one pass: Poly Haven fir_tree_01 (CC0) LOD2, its stem dropped, model height 14-42 % mapped onto [dead-limb base, crown base] with the needles removed, 42-100 % onto [crown base, top], the trunk's lean followed (`tools/kit_w129/w129_trees.py`). Cost is the catch: a full LOD2 crown is 35-66 k phone triangles (needle cards doubled), so 68 crowns had to be thinned to ~47 % near, less far, to stay inside 1.5 M (stand 1.45 M, textures 593 MB).
- (30 Nov 2026, W129) Thin whole branches, never loose pieces: dropping random connected pieces left needle sprays floating in mid-air. Group each spray and side twig with the nearest main branch (KD tree over face centres) and keep or drop groups whole.
- (30 Nov 2026, W129) There is no CC0 scanned burnt-bark set on Poly Haven or ambientCG (searched burnt, burned, charred, charcoal, scorched; also ShareTextures and cgbookcase). Draw the char from a real bark scan's own height map (black blocks on the plates, browner furrows, the char edge following the plates) and say so in the result.
- blender-render lessons (kept here: this worktree has no copy of that skill):
  - (30 Nov 2026, W129) Poly Haven LOD meshes store UVs as a CORNER FLOAT_VECTOR attribute "UVMap", not a uv layer; append only the LOD objects with `bpy.data.libraries.load(link=False)` and read with `foreach_get` (also `image.pixels.foreach_get` for height maps). The whole stage with 3 renders at 1206x2622 took 68 s.
  - (30 Nov 2026, W129) An even Voronoi crack pattern reads as crazy paving: stretch it along the grain (y x 0.4), vary crack width with noise, and let the scan's grain and metre-size light and dark patches show through.
  - (30 Nov 2026, W129) Give new parts their own random stream (a second `default_rng`), so the old parts keep their draws and stay comparable with the earlier try.
