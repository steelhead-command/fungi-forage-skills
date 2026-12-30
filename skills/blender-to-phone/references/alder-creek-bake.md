# Alder creek hand recipe (scene.v1/v2, W1-W12, mini)

Version 0.3, 6 Nov 2026 (moved out of SKILL.md in the W27 review, unchanged). The first real run: Alder creek, Mac mini M4 16 GB, Blender 5.2. Sources: `Art/engine/alder_creek/STEP1.md`, `STEP3.md`; scripts in `Art/engine/alder_creek/tools/`. Read with SKILL.md; the general rules there win.

## Scripts (Art/engine/alder_creek/tools/)
- `run_bake.zsh build|bake|export` -> `bake_patch.py --stage <stage>` (each stage resumable; skips what is on disk).
- `usd_post.py`: pxr material authoring, USDZ packing, `alder_creek_scene.json`. Run with Blender's Python:
  `/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13 tools/usd_post.py`.
- Check: `python3 handoff/v5/board/contracts/check_scene.py Art/engine/<forest>/<forest>_scene.json`.

## Recipe
1. **Export the world.** `zsh Art/forest/v4-rollout/run_forest.zsh <forest> --mode export --out ../exports/<forest>`.
   Alder creek: 54 s wall (build 45 s, peak 2.2 GB); world.blend 83.8 MB, world.usdc 136 MB, 152 spot + 3 viewpoint empties.
   The .blend is in viewpoint 0's frame (rotated 9.84 deg, origin at viewpoint 0): write meshes in game-aligned axes.
2. **Pick the log and bracket spot** that meet C3 (Alder creek: log:805, r 0.26 m, 1.75 m, fallen; spot s0069 log_side,
   2.9 m from viewpoint 0, clearance 0.34 m, light 0.72; the W2 app's default).
3. **Count before cutting.** Count realized triangles per category (depsgraph instances) in the 25 m [p] patch.
   Alder creek: ~600 M. Decimation alone cannot reach the budget; decide per category.
4. **Build** (`run_bake.zsh build`, 102 s incl. 48 impostors in 67 s; saves `bake/phone_build.blend`):
   - Ground within 25 m: 1.41 M -> 420 k, planar UVs. Far ground (50 k) + skirt (20 k) kept as backdrop.
   - Hard things (logs except the pick log, log moss, stones, creek rocks, stumps) decimated: 98 k. Creek 6.7 k.
   - Trunks (lathe bark + twigs + kit tree bark and limbs) 302 k; lathe crowns 260 k.
   - Every other plant: 3 crossed alpha cards each, impostor per kind rendered from the side under a white sky
     (512 or 1024 px). Alder creek: 7,549 plants, 48 kinds, 22,647 quads = 45 k triangles.
   - Realized litter / needles / twigs / cones (5.7 M) are a bake source only, never exported.
   - Kit tree wood gets its own 2048 atlas, one grid cell per triangle (smart UV gave thin limbs zero-area UVs).
   - Atlases: pack all a group's islands in one multi-object edit-mode `uv.pack_islands`, not per-object tiles.
   - Linked library materials made local; litter shader uses Geometry > Random Per Island, not Object Info > Random.
   - Flip face winding up / out on copied or hand-built faces (creek, collar) before baking.
5. **Pick log + ground strip.** Cut the pick log (+ its moss) out of the logs: 7.1 k. Ground within 0.75 m of its axis
   (~1.5 m strip): 58 k, lifted 3 mm, with a matching hole in the patch ground.
6. **Grown-in bracket** (C3). Place the species model from Art/finds3d at the spot with that spot's V4 W3a parameters
   (Alder creek: 15.8 cm, yaw 5.3, pitch -0.7 deg = level with the ground on a fallen log). Sink the attachment into the
   bark (4.3 cm) so the woody tissue joins straight onto the wood. Measure, do not assume:
   - true size: measured width 14.2 cm (8-22 cm), 5.3 cm out from the bark;
   - pores down: area-weighted mean normal of the pore surface, Blender z: -0.972 (must be below -0.9); top +0.718;
   - woody collar: a fillet 3.5 cm wide, 14 mm high at the bracket to 0 at 3.5 cm, colour baked from log AND bracket;
     moss lip only if the log has moss there (s0069: log_mossy 0.0, so bark only);
   - contact ring: EMIT-bake a factor of 0.45 at the attachment edge, falling off over ~1.5 cm (twice as far below the
     shelf), multiplied into the pick log's and collar's lightmaps.
7. **Bake** (`run_bake.zsh bake`; Cycles, Metal GPU, the source light, fog box off):
   - Copy the source scene's shadow rule first (spray cards and lathe trees cast no sun shadow; the dapple sheet does).
   - Colour = DIFFUSE colour, 16 spp; ground selected-to-active from full-res ground + litter.
   - Lightmap = DIFFUSE direct + indirect, no colour (irradiance with AO in it), 64 spp, PNG: irradiance = png^2.2 x 4.
   - Time the biggest lightmap first, then set samples to stay under ~4 h. Alder creek: ground 4096 px at 64 spp = 297 s
     -> ETA 0.34 h for 59 M texels, so no lowering. Measured bake 602 s total (cards 149, pick ground 43, pick log 27).
   - Sizes: ground near + cards 4096; hard / bark / crowns / pick log / pick ground 2048; far ground, skirt, creek,
     bracket 1024; collar 512.
   - Bare bark: 512 px, 20 cm square, ortho, the bark where the bracket sat, same light.
8. **Match brightness to the reference pictures.** Render the baked patch from training view 0000's camera and compare
   linear luminance with that training image. Alder creek: 0.0236 vs 0.0689 (2.9x dark); gain 2.626 -> 0.0715 (+3.7 %).
   The gain goes in `phone:lightmap_max` (4 x 2.626 = 10.5) in USDZ and scene.json; light, sky, exposure unchanged.
9. **Export + USDZ** (`run_bake.zsh export`, then `usd_post.py`). USD x east, y up, z south, metres, upAxis Y
   (game = (x, y, -z)). Per mesh UsdPreviewSurface: diffuseColor = colour (st), occlusion = lightmap.r (st1); cards
   opacity = alpha, threshold 0.5; full RGB lightmap on `phone:lightmap`, `phone:lightmap_uv`, `phone:lightmap_max`.
   Phone: lit = colour x irradiance x 2^0.75 (the source exposure). Check every `inputs:file` resolves in the .usdz.
10. **scene.json + check.** usd_post writes triangles, texture MB, bracket x/y/z/width/pores_down, viewpoints, bake info.

## Measured result (Alder creek)
| file | triangles | textures GPU / file MB | USDZ MB |
|---|---|---|---|
| patch | 1,166,518 | 422.9 / 46.3 | 111.0 |
| picklog | 65,346 | 67.1 / 3.5 | 6.1 |
| bracket | 11,034 | 8.4 / 0.2 | 0.8 |

## Check
- `check_scene.py <forest>_scene.json` prints PASS (files present, contract scene.v1, budgets, no zero numbers).
- Pick log and bracket land at their game positions (Alder creek: bracket USD z 1.40-1.62 = game z -1.51).
- Pore normal below -0.9, top positive, width 8-22 cm, all measured in the build log.
- No black objects: zero-area UV triangle count per object before baking; lightmap means not ~0.01.
- Mode B vs mode A luminance from the same camera within ~5 %.
- Stills: patch from viewpoint 0, pick log with bracket, bracket underside, match_0000.


## Lessons from the Alder creek runs (5-6 Nov; folded into SKILL.md's bake rules)
- 2026-11-05: decimation cannot reach a phone budget from a 600 M-triangle forest; count the realized triangles per category first (depsgraph instances), then decide: ground and hard things decimated, plants as cards.
- 2026-11-05: copy the source scene's shadow rule (visible_shadow off on sprays) into the bake, or the lightmaps go much darker than the pictures (ground mean irradiance 0.18 -> 0.30 with the rule).
- 2026-11-05: per-object square tiles waste ~90 % of a shared atlas; pack all the group's islands in one multi-object edit-mode `uv.pack_islands` instead.
- 2026-11-05: check face winding before a lightmap bake: the copied creek and the hand-built collar faced down / into the log and baked black; flip to face up / out first.
- 2026-11-05: Blender 5.2's `wm.usd_export` has no `visible_objects_only`; author phone materials afterwards with pxr (Blender's bundled python3.13 has it). `UsdUtils.CreateNewUsdzPackage` rewrites texture paths into "0/"; check that every `inputs:file` resolves when opening the .usdz.
- 2026-11-05: zsh aborts a whole `rm` when one glob has no match; delete with `find ... -delete` in resumable pipelines.
- 2026-11-05: a copied object keeps the ".001" name when the original still exists; match group names on the base name.
- 2026-11-05 (fix round): smart UV project on the kit tree wood (thin limbs, 60 % of 79 k triangles) gave zero-area UVs and baked pure black; its own 2048 atlas with one grid cell per triangle fixed it (lightmap ~0.2, was ~0.01).
- 2026-11-05 (fix round): materials linked from a library are read-only: the bake finds no image target and skips them silently. Make local copies first.
- 2026-11-05 (fix round): the litter shader used Object Info > Random, so the realized litter (one object) baked every leaf the same pink; Geometry > Random Per Island fixed it.
- 2026-11-05 (fix round): the baked patch was 2.9x darker than the training views from the same camera; one lightmap gain (2.626) fixed it to 3.7 %. Still slightly less green (G 0.234 vs 0.264).
- 2026-11-05 (fix round): an EMIT bake of a procedural factor (distance to the attachment in the bracket's frame) multiplied into the lightmap gives a crisp contact ring that the 64 spp lighting bake alone does not.
- 2026-11-05 (mini, W6): the Blender "phone look" stills (colour x lightmap x gain) must sample the lightmap in full RGB, as the app's material does: a still that averaged it to grey hid the warm low sun and sent a fix round after the wrong cause. Also: removing big alpha cards can expose old bake faults behind them (W6: spruce crowns 90 % black from broken UVs; birch trunks black from overlapping lightmap islands; stump tops black from downward faces). Give every object its own lightmap island with a margin and re-check the black-face share after any declutter.
- 2026-11-06 (mini, W12): anything floating a few mm over a baked surface (close-range detail patches, a ground skin, a far backdrop ring, a decal) must be hidden in the lightmap bake, and must not reuse an old lightmap once its surroundings are re-baked: a skin reusing the W6 pick-ground light read as a pale strip next to the newly fern-shaded ground; it needed its own lightmap.
- 2026-11-06 (mini, W12): turning faces by a geometric inside / outside test (a ray along the normal meets a back face) flipped good faces where several logs share one mesh (0 -> 57 back-face rays in a close-up); vote by what the look cameras actually hit, front or back, and leave unseen faces alone.
- 2026-11-06 (mini, W12): ray casts "down to the ground" in the baked forest hit the dapple gobo sheet and tree cards first (3,634 of 3,635 plant placements rejected); skip them. Clamp value-noise lookups too: out-of-range coordinates extrapolated to huge values and one find got 0 of 1,100 needles.
- 2026-11-06 (mini, W12): a find's decal in its own stub file cannot follow a re-made ground; move the decal's jobs (contact darkening, litter) into the ground layer and drop the decal, or keep the old colour and multiply in the new photo's high-pass detail (mean 1: ring 3-5 % luminance, no hue shift).
