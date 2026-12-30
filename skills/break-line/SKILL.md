---
name: break-line
description: "Split a game mushroom into the part that comes away in the hand and the torn tissue left behind (on wood for a bracket, in moss or soil at the stem base for a ground mushroom), with a fine natural tear, both parts baked in the forest light and exported per contracts/scene.v2 (file, stub_file, pivot on the break, break position and pull direction). Use for 'break line', 'tear', 'stub', 'what stays on the log', 'two-part find', 'pick leaves tissue', and later for the knife cut, which reuses the same line. Not for building the mushroom itself (fungi-mushroom-builder) or baking the forest (blender-to-phone)."
---

# break-line

Version 0.3, 6 Nov 2026 (W27 skill review). 0.1 W9 (red belt, mini); 0.2 W13 (what the engine reads); 0.3 folds W9-W10 lessons into the recipe, adds the W20 clusters and stocky stems (dark honey fungus, blue knight) and scene.v3.
Whole path for a new find (model -> break -> scene.v2 -> Pick v3 -> close pose -> tests): `.claude/skills/pick-feel/references/new-find.md`.
Sources: `Art/engine/alder_creek/STEP-W9.md` + tools `w9_break.py`, `w9_post.py`, `w9_sheet.py`, `run_w9.zsh`; W20 per-species break tools in `Art/engine/w20_finds/<species>/` (ls/v5-oregon-art).

## Rules (quoted from DECISIONS-V5)
- V19: "the bracket breaks inside the mushroom, leaving mushroom tissue on the log"; the line "shouldn't be too jagged. It should be really fine jagged, so natural that nobody would take it for a 3D render." Looks only for now. Knife: later. Stub regrowth: later.
- V19, ground species: "the mushroom alone breaking off clean at the stem base"; lifting moss and soil is not built ("Don't even add that").
- V41: the 4 demo species (northern red belt, Pacific golden chanterelle, dark honey fungus, blue knight), each only where a source says. V43: the red belt on dead logs. Flesh colours and textures only from each species profile, quoted.
- V44: every find is baked in its place's light like the rest of the app; no live lighting.
- Contract scene.v2 (forest kits) / scene.v3 (Oregon stands carry the same find fields in their `finds` list): `file` pivot on the break centre; `stub_file` stays in the scene after the pick, baked in the same light; `break` {x,y,z,nx,ny,nz} in the find's own game frame (x east, y up, z north, the same frame as the entry's x,y,z; agreed with the MacBook 5 Nov 21:25).

## Recipe
1. **Where the line runs.** Inside the mushroom, never on the host: a bracket 7-17 mm out from the bark following the log's curve [p] (the shipped W9 red belt runs 4-17 mm, tilted so the top keeps more tissue); a ground mushroom a few mm to ~1 cm up the stem [p]. Tilt it 10-25 deg (one side 2-4 mm higher) so it never reads as a cut; on thick stems (3 cm+) use 12-15 deg or a lower centre, or the high side of the stub stands 1.5-2 cm up (W20 blue knight).
2. **One fracture, two faces.** Weld and fill the source first (lathe species: weld at 2e-4 to 3e-4 units, since `fmb_common.lathe` clamps pole radius to 1e-4 and leaves pinhole rings at 1e-5), triangulate the cutter, then boolean with MANIFOLD (EXACT left holes). Both faces come from the same cutter, so they interlock and share one material. Clusters (dark honey fungus: 6 bodies + base as overlapping shells) are unioned into one solid first; stem axes come from lathe row centroids (rows of `segs` verts), never a PCA of a thin band, and stem radius from rays out of the axis.
3. **Relief at three scales**, on a dense bake-source copy only (the phone mesh stays light; displacement finer than ~4 grid cells spikes, so sub-grid grain goes in the baked bump and colour): chunks as two domain-warped Voronoi scales (2-4 and 6-12 mm, warp 0.3-0.5, crisp F2-F1 edges), 1-4 mm deep at stepped heights, 20-30 % flatter areas and some 3-6 mm deeper tears; fBm at 0.5-1 mm; fibres 0.1-0.5 mm stretched 1:6 along the growth/stem axis (Voronoi on (u, v, h / 6)), stepped. Stems: fibre bundles 2-3 mm across at +-0.9 mm, ~10 % pulled 1.5 mm deeper; skin overhanging in 2-4 lobes (+1-1.5 mm), rim band 0-2 mm wandering. No anisotropic or fur noise in any break material; box/triplanar projection on the break (planar UV stretches down walls). Bake normal, AO and cavity onto the phone mesh, then multiply cavity/AO 25-40 % into the albedo, because the phone look is unlit [p, from the W9 critic].
4. **Edges are noise only.** 2-8 mm features, times a low-frequency mask so 30-50 % of the edge is almost smooth and some stretches tear 3-6 mm deep. No modulo, wave or saw nodes anywhere in the chain.
5. **Colour from the profile.** Flesh colour and texture words quoted from the species profile (red belt: Kuo, "Flesh: Creamy ... leathery to woody"; Pacific golden chanterelle: "Whitish to paler than ivory yellow" S9). Isotropic grain with browner pits, colour by depth, warm cream with linear albedo <= 0.65, AO (6-8 mm) 25-40 % into the torn albedo. The SAME flesh treatment on part and stub. Mark estimated hexes as ESTIMATE in the accuracy ledger.
6. **Bake.** The stub's outer skin with the part present (no seam before the pick); the stub's torn face with the part hidden; the part's skin with the stub present; its torn face in a second pass with the stub hidden (coincident faces bake black; composite by a face mask). White-balance torn-face and skin lightmaps to a warm neutral, luminance kept: open faces bake sky-blue (B/R ~1.5) and a clump's caps bounce their colour onto its own stems and gills (W20 dark honey: caps salmon, stems plum, skin lightmap R/G 1.43 vs log 1.21). Before reading any colour, grep the bake log for "does not exist": a missing texture renders magenta and bounces (W20, a removed worktree).
7. **Export.** Part USDZ with its origin on the break centre; stub USDZ in the patch frame (placed at the origin like the patch). Add the finds entry and run `check_scene.py` on the EngineLab copy of the json.
   What the engine reads (W13): `break` x, y, z = area centroid of the torn face and n = the pull direction, both in the game frame (x east, y up, z north, the entry's own frame); also write `break_usd` (z flipped) and a `break_note` saying so. Pick v3 pivots at `break` and pulls along n with no further transform: red belt n = out of the log, 33 deg up; chanterelle n ~ up the stem axis (0.09, 1.00, -0.01). A ground stub file holds the stem base and its litter and is always shown; a bracket's stub shows only after the pick. Name the part so its entity name holds "find", "bracket" or "mushroom" (EngineLab prefixes ground parts `find_`), or the clipping test counts it solid.
7b. **Contact and litter** (stays in the stub file, always shown for ground finds): a ground find with no litter reads "a cork on a felt table". Needles tapered, bowed, flat-section, in 3 layers (10 % resting up), dark browns from the find's own litter photo, half sunk, density fading out with a ragged edge (a uniform disc reads as a nest; straight constant-width strips read as toothpicks); a few needles leaning on the stem below the break; moss as domed clumps of short shoots; crumbs 0.8-1.5 mm, shaded underneath; a soil/needle collar at the stem base. AO about 8 mm (45 mm read as a dark halo), damp ring 0.15. On wood (cluster on a log): seat the base pad on the real log surface (project, sink 2-3 mm, the lowest 12 mm of the stub on the bark), drape cords on the bark and bury 30-50 % (no cord tip in air), AO contact ring on the log. About 3.5 k triangles a find. Where the ground is re-made, move the contact into the ground layer and drop the find's decal (blender-to-phone).
8. **Stills for the critic.** Before, after (stub alone), part alone, and 15-18 cm tight shots of both torn faces; the realism critic judges the tight shots first.

## Critic checklist (what failed W9 round 0)
- Flat cut with soft bumps 2-5 cm apart; face std dev under ~10/255 at 18 cm (aim for 20-35).
- Felt, fur or brushed-hair texture; "slice of bread", "plaster", "sponge".
- Periodic saw-teeth or evenly spaced notches on the outline.
- Stacked, gapped shells behind the face instead of one solid with thin, continuous rims.
- Leftover skin colour zones on the stub reading as a flat sticker patch.
- Popcorn / cauliflower / crackle-glaze bread relief, a pale outline band, rim lobes overhanging like drips, evenly spaced teeth (W20).
- A stub or pad floating over its host; a cold blue-white torn face; salmon or plum colour drift in the bake.
- Stair-stepped texture seams along a rim band.

## Knife (later)
The knife reuses step 1's line with the relief turned off (a clean, slightly wavy cut) and the same two-file export.

## Scores
W9 red belt 2 -> 3/10 (round 1); W10 chanterelle tight shots 2/10 round 0; W20 dark honey fungus median 3 (tight stub 2) and blue knight median 3 at round 0, fix round 1 not re-scored. Luke on the phone, 6 Nov: "Not only is the bracket fungi great, but the chanterelle is also perfect." Realism is logged, not gated (CODEBOOK game art gate).

## Lessons (newest last; W9-W20 folded into the recipe on 6 Nov, W27)
- 2026-11-05 (W9): the first break scored 2/10 blind although closed and fine-grained: grain without chunks, pits and baked cavity is not a tear.
- 2026-11-06 (W13): W9 and W10 exports loaded with no code change beyond reading `finds`; the break centroid as pivot and n as pull worked for both kinds.
- 2026-11-06 (W20): a lathe species welds into one closed mesh with `blue_knight/weld_test.py` (join, weld seams at 1e-5, collapse pole rings, report boundary / non-manifold edges and volume); reuse it for any lathe species before the boolean.
