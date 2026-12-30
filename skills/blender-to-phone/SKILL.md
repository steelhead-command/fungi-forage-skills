---
name: blender-to-phone
description: "Turn a Blender place into a phone scene for FungiV5 (scene.v1/v2/v3): forest stands (the Oregon stand generator, one command per stand), the table map, lab and grow rooms, and finds. Count triangles per category, decimate hard things, plants as crossed alpha cards, pack atlases, Cycles-bake colour + lightmap, match brightness, place grown-in finds, author USDZ with pxr, write the scene json and run check_scene. Use for 'bake for the phone', 'patch USDZ', 'make stand D1S1', 'table map', 'lab room export', pick log or bracket USDZ, black faces after a bake. Not for splat training views (splat-forest RENDER.md), the RealityKit side (realitykit-world) or dressing choices (forest-dressing)."
---

# blender-to-phone

Version 0.3, 6 Nov 2026 (W27 skill review). 0.1 W1 (Alder creek, mini); 0.2 new-find link; 0.3 adds V44 (everything baked), the Oregon stand generator (W18), the table map (W17) and rooms (W25), folds W1-W25 lessons into the bake rules and moves the long recipes to `references/`.
- Alder creek hand recipe, measured numbers and every W1-W12 lesson: `references/alder-creek-bake.md`.
- Oregon stand generator (stages, timings, what each habitat still needs, ETA): `references/oregon-stands.md`.
- A new find's whole path: `.claude/skills/pick-feel/references/new-find.md`.

## Rules (quoted from DECISIONS-V5)
- **V44**: "The whole app's base is basically made with baked": every place (forest stands, table map, labs at every tier, grow rooms, market, home base) "modelled and light-baked in Blender offline, exported per scene.v2/v3 (which require the `bake` block), and shown in the app with the kit's one unlit baked-look material (with rim and fog). No live lighting, no other render path. A new place that does not follow this fails its check."
- **V29**: one Oregon map; "the table map and every stand are cut from the same height data" (map.v1 `h()` from `derived/oregon_height_f32.raw`, never re-made; detail under 0.5 m). 30 mushroom spots per stand. V42: new growth = 33-51 years.
- **V41 / V43**: a species only in stands where a source in RESULT-W20 says it grows ([p] cells stay off); the red belt on dead logs in stands that have logs, its own chance per log spot and per stand. W19: the generator reads placement straight from the board's species file (`handoff/v5/board/species/v5-species.json`, species.v1: `yes` placed, `if_logs` red belt log spots, `unclear` / `no_source` off) and records its sha256 in each stand json; no copied table; never place a species by guess.
- C3: true size; brackets 8-22 cm, at most three per log; pores face the ground, woody tissue joined straight onto the wood; on a fallen log shelves form level with the ground.
- V36: "No flame in the big lab" (graduate lab: laminar flow hood, warm cupboard, cold store). V37: grow rooms start with bags inside (oyster, shiitake); the outdoor yard is the last step.
- Budgets [p]: a forest patch at most 1.5 M triangles and 600 MB of GPU textures; pick log 100 k. A USDZ in git stays under 100 MB (no LFS): that caps the table map's colour at 4096. Never compress art otherwise. (13 Dec 2026: the 1.5 M triangle, 600 MB and "never compress" lines are placeholders, not phone limits; nothing has been measured on the phone. See "Research 13 Dec 2026" below.)
- Heavy jobs under the one-heavy-job lock (`wt-v5-rules` lock.zsh, FGC_WAIT=240 on the mini) and the freeze guard; never nest run_heavy.zsh inside lock.zsh (same lock file). Bake intermediates, EXRs and .blend files stay outside git in `exports/`.

## Which path
| Place | Path | Contract |
|---|---|---|
| Oregon forest stand | `zsh Art/maps/oregon/stands/tools/make_stand.zsh <stand id>` (7.1 min a pass, 3 passes with critic rounds) | scene.v3 kind forest + spots json |
| Table map | `zsh Art/maps/oregon/table/run_w17.zsh` (build_table.py, usd_table.py, check_table_scene.py; STEP-W17.md) | scene.v3 kind table |
| Lab or grow room | `Art/engine/grad_lab/` (W25 tools; STEP-W25.md); grow rooms follow the same pattern | scene.v3 kind room |
| A single forest patch by hand | `references/alder-creek-bake.md` | scene.v1/v2 |

## Bake rules (every place; folded from W1-W25)
1. **Count before cutting**: realized triangles per category (depsgraph instances). Ground and hard things decimated, plants as 3 crossed alpha cards with side-lit impostors, litter/needles a bake source only.
2. **UVs**: every object its own lightmap island with a margin (overlaps bake black); thin limbs get a grid cell per triangle, never smart UV (zero-area = black); pack each group's islands in one multi-object `uv.pack_islands`; count zero-area UV triangles before baking.
3. **Before the bake**: make library materials local (linked ones are skipped silently); copy the source scene's shadow rule (sprays cast no sun shadow, or lightmaps go dark); flip winding up/out on copied or hand-built faces, voting by what the look cameras hit (never a geometric inside test where meshes share); hide anything floating a few mm over a surface (skins, decals, backdrop rings) and give it its own lightmap after any re-bake; per-leaf variation via Geometry > Random Per Island.
4. **Bake**: Cycles, Metal GPU only; colour = DIFFUSE colour; lightmap = DIFFUSE direct + indirect, no colour, PNG with irradiance = png^2.2 x max. Time the biggest lightmap first and set samples for under ~4 h. Low-frequency colour can go into the lightmap (irradiance x colour / tile mean) so a repeating photo tile becomes the colour, with no app change. Indoors: a denoiser that keeps shadow edges, or painted walls go blotchy (W25). Map hillshade: a 55-60 deg sun, or gap shadows read as combs; trace shadows at every texel (sparse steps print dashes) (W17).
5. **Match brightness** to the reference (training view or approved still) with one gain in `phone:lightmap_max`, and judge Blender "phone look" stills by sampling the lightmap in full RGB, as the app does.
6. **Thin glass** stays above the app's 0.5 alpha cut-off or uses a blended material (the app swaps it to unlit transparent); name glass and moving prims clearly in the USD (`userProperties:group`) (W25).
7. **Export**: Blender 5.2's `wm.usd_export` has no `visible_objects_only`; author phone materials afterwards with pxr (Blender's python3.13): UsdPreviewSurface diffuse = colour (st), occlusion = lightmap.r (st1), full RGB on `phone:lightmap`, `phone:lightmap_uv`, `phone:lightmap_max`; cards opacity threshold 0.5. USD x east, y up, z south, metres. `UsdUtils.CreateNewUsdzPackage` rewrites texture paths: check every `inputs:file` resolves. Write the `bake` block (V44) and run `check_scene.py`.
8. **Ground and land cover**: 30 m land-cover squares must be edge-warped (99th-percentile shift ~20 m) and lightly blurred, or they show as blocks (W17). Never smooth a "must clear" correction with a moving average; use a running max (log tops ended 2.8 cm under the ground).
9. **Scripts**: zsh aborts a whole `rm` on one unmatched glob (use `find ... -delete`); copies keep ".001" names (match on the base name); ray casts "down to the ground" must skip gobo sheets and cards; clamp value-noise lookups; a patch script must parse before it writes the file; never edit the stand tools mid-run (each stage re-reads them).

## Check
- `python3 handoff/v5/board/contracts/check_scene.py <scene json> [map.json]` PASS (files, contract, budgets, `bake` block); `check_spots` for stands.
- No black objects (lightmap means not ~0.01; black-face share re-checked after any declutter); every find measured (width, pore normal below -0.9, seated on its host).
- Stills from every viewpoint + each find + a before/after sheet at the same cameras for the blind critic; realism is logged, not gated.
- sha256 list in the delivery mail; the MacBook uses only matching files.

## Recipe: an art branch into the game (W106, 28 Nov 2026, first real use; reiterate it each time, V166)
Use when a finished Blender set (a stand's whole file set) goes into the phone game behind a Settings row. Worked example:
W109d's 19-file D1S1 set, folder `fern_try/oregon_D1S1`, row "Fern floor" (`FungiV5/Sources/FernFloor.swift`).
1. **Bring the set in whole.** Copy every file of the set out of git byte for byte (`git cat-file blob "${B}:<path>" > <file>`;
   in zsh write `${B}`, since `$B:A...` is read as the `:A` modifier), never re-export or recompress. Put it in its own
   folder under `FungiV5/Resources/<name>_try/<forest>/` when its names clash with live files, as `type: folder` in
   project.yml, and leave it out of Beta and Release by folder name (`EXCLUDED_SOURCE_FILE_NAMES ... <name>_try`).
2. **sha256.** Commit the set's own checksum list beside it (here `W109d_phone_sha256.txt` verbatim, plus
   `fern_try.sha256` with folder-relative paths for build_check), and a hosted test that hashes the app bundle's copy of
   every listed file. build_check checks the folder by path and skips it in its by-name index.
3. **Game picture equal to the Blender picture, by number.** Load the set in a hosted test, render the same pose as the
   Blender still (eye within 2 cm, heading, pitch, fov), and compare mean floor hue and saturation, pink share and green
   share over the same area with margins set before looking. Find which prims fill the area first (darken one prim at a
   time). If they do not agree, stop and report; never widen a margin after looking.
4. **The row.** A new key, on by default in Debug (`?? debugBuild`), the flag on under `-silent`, its off remembered,
   D1S1 (the one stand) only, a golden or other patch wins, folder missing = the stand's own files. Test each rule with a
   private UserDefaults suite, and that off loads exactly what loaded before (same folder, note, triangles, finds). The
   speed note names the folder (`PerfNotes.art(prefix:folder:)`); the find-model list skips the folder.
5. **All finds pick.** A hosted test loads the set through the row's own loader and picks every find with the scripted
   pull (`play.pick()`, 3 s of frames, `play.picked`, `resetPick()`).
6. **Memory off and on.** Two separate fresh Simulator launches (map -> pin -> stand, `-debug`), reading the game's own
   speed note (`memoryMB`, `loadMs`, art list); the phone reading after Luke's round.
7. **Tester and store builds unchanged.** The Beta and Release exclusions are tested from project.yml, and the existing
   Settings-row touch tests gain the new row's id.

## Lessons (newest last; W1-W25 folded above on 6 Nov, W27; full history in references/)
- 2026-11-06 (W17): a square map seen in phone portrait fills ~25 % of the screen height; the width sets the field of view (48 deg h / 88 deg v). Crowns at 1:20 000 are 0.3-0.5 mm: one crown per jittered cell made at 2x and box-filtered reads as forest (renormalise the forest mean, K 0.53), where blurred clump noise read as camouflage.
- 2026-11-06 (W18): add new relief after the viewpoints are chosen and draw every new feature from its own seed, so before/after compares like for like. A 10 cm cap is >= 25 px only within ~3.5 m at 1200 px / 70 deg: sort "open" find candidates by distance.
- 2026-11-06 (W18): place a kit by the numbers it states, then check them: a torn face must lie wholly above the old ground + 1 mm (rounded sunk stub bases passed a weaker test).
- 2026-11-06 (W18 no-clip): D1S1 passed every still and failed the phone emulation (510 solid back-face hits, 5 under-ground
  rays). The holes were not the stumps but the open ends of floor-litter twigs and cones, snag tops and vine maple stem tips:
  close every tube when the generator makes it, and let the `seethrough` stage fail the stand rather than trusting stills.
- 2026-11-06 (W18 no-clip): two-sided cards would have cost +200 k triangles with 30 k of budget left. Turn faces seen only
  from behind (free, 103 k faces), twin only faces some eye sees from both sides, and rank twins by back view (area x cos /
  distance^2) under the budget: 45 % of the candidate triangles gave 98 % of the back view and cut card back rays by 98 %.

## Lessons (newest last; W1-W25 folded above on 6 Nov, W27; full history in references/)
- 2026-11-06 (W17): a square map seen in phone portrait fills ~25 % of the screen height; the width sets the field of view (48 deg h / 88 deg v). Crowns at 1:20 000 are 0.3-0.5 mm: one crown per jittered cell made at 2x and box-filtered reads as forest (renormalise the forest mean, K 0.53), where blurred clump noise read as camouflage.
- 2026-11-06 (W18): add new relief after the viewpoints are chosen and draw every new feature from its own seed, so before/after compares like for like. A 10 cm cap is >= 25 px only within ~3.5 m at 1200 px / 70 deg: sort "open" find candidates by distance.
- 2026-11-06 (W18): place a kit by the numbers it states, then check them: a torn face must lie wholly above the old ground + 1 mm (rounded sunk stub bases passed a weaker test).
- 2026-11-06 (W19): a young, thin-stemmed stand on a slope showed what D1S1's big trunks hid: the far wall was never in the
  exported patch (hidden for the bake, dropped by the RENDER-mode export: 10,139 void rays) and grazing rays slipped through
  T-junction slivers at the ground seams. Export the wall, snap every ground edge to the coarser neighbour, hang a skirt
  under each seam, close every trunk. A kit can pass old growth and still fail the next habitat: run the see-through stage
  on the first stand of every new kit before trusting it.
- 2026-11-06 (W19): seat a wood find by the kit's wood line (z = 0), never its lowest vertices (buried cord tips lifted the
  honey fungus 29 mm off the stump), and keep a sawn stump top near flat or the pad cannot sit on it.
- 2026-11-11 (W235b): Bake one bed or prop per Blender run and leave far grass out of sheet scenes: W235b went to 6.66 GB baking five patches in one run (limit 6 GB).
- 2026-11-11 (W210c): a hidden prop's baked shadow can be fixed without a rebake: map the prop's footprint (plus ~3 cm) through the surface's lightmap UVs (`st1`) to texels, fill them from the surrounding texels (Laplace fill), and repack the USDZ with `usdzip` in the same file order. Blender's bundled Python has `pxr`, numpy and OpenImageIO for this.

## Research 13 Dec 2026 (card W908; from the art board's research/RESEARCH-FOREST-REALISM-1213.md, sections 7 and 8)
- Store light maps against their real brightest value, and never save a light map as JPEG (the JPEGs printed blotches the stills never showed). Check that the middle half of the ground uses more than about 20 brightness steps. Source: research s1 avenue 1 and s7 (lane count: about 6 steps over most of the ground before the fix; in-repo stand_gen.py).
  - Measured 13 Dec: after the fix (rounds r6/r6a) the near ground reached 15 steps, not 20+, because one light gain per place lets the bright crown cards set the maximum (RESULT-W903 open question 3). Ways past it are listed there, none tried yet.
  - Measured 13 Dec: the light fix changed the picture, not the score (fair critic 4.9, 4.9, 4.9; sheets/W801/CRITIC-R6-FAIR.md). The critics' top give-aways are shapes (tree bases, crown cards, floor, cap), so light alone will not move it.
- Pack the bark and card light pictures tighter: they are 80% and 44% empty. Or split near trees from far ones. Source: research s7 (lane measurement of today's atlases).
- The 1.5 M triangle, 600 MB and "never compress" lines are placeholders, not phone limits. Say so wherever they are used (noted in the W57 section below too). Source: research s7 and the header ("nobody has timed a forest place on your iPhone so far"). Note: dropping "never compress" needs Luke's yes (research E10 is marked [YES]).
- The texture count leaves out mipmaps, so real memory use is about a third higher than the count says. Source: research s7.
- On iOS, textures can't be compressed while the game loads: that option is off on iOS (it works on Mac only). Compression has to be done ahead of time, and whether RealityKit keeps such textures small on the phone is untested. Source: research s8 correction 1; developer.apple.com/documentation/realitykit/textureresource/compression.
- Never copy a built stand folder to skip stages: the built scene holds full file paths, so the copy's bake wrote 31 files into the original round's folder. Run full rounds only. Source: RESULT-W903 open question 1.
- Keep GOLD_THIN_SPOTS in the chain (chain_gold.zsh's default), not on the command line: r5d's four spots were set on the command line, so r6 silently ran the chain default of two spots and r5c's thinning. Source: RESULT-W903 open question 2.

## W57 yard art (7 Nov 2026, mini)

### W57 outdoor yard: blender-to-phone lessons (7 Nov 2026)

Card W57 (V5 board) aimed to bring the whole yard (five bed kinds, compost pit, paths, fences, farm stand, basket and outbuilding) into the phone in the baked unlit look (emission = colour x lightmap). Budget for the whole yard: 1.5 M triangles and 600 MB of textures (placeholders, not phone limits: 13 Dec 2026 research). **The whole-yard build, bake and export never ran.** The full-chain job (run_w57_r4.zsh) stayed queued behind the lock deadlock for rounds 1-5, so the phone still carries the W44 yard (yard_patch.usdz, yard_scene.json). The lessons below come from bench rounds and from the export plan as written.

### Budgets: measured vs estimated

| Element | Triangles | Textures | Basis |
|---|---|---|---|
| bed_shiitake_logs | 64,961 | 256 MB (15 maps at 2K) | measured r3 |
| storage_basket | 80,514 | 13.9 MB (4 files) | measured r3 |
| outbuilding_exterior | 92,549 | not baked | measured |
| bed_compost | 75,102 (r3), about 105k (r4) | about 357 MB | r3 measured, rest estimated |
| bed_straw | 182,995 | not measured | measured r5 |
| bed_manure | about 160-170k | about 330 MB in Blender, 20-27 MB on the phone | estimated |
| compost_pit | about 125-130k | about +100 MB | estimated |
| paths | about 250-300k | about 53 MB | estimated |
| fences | about 110-170k | about 18 MB | estimated |
| farm_stand_stall | about 256k | about 341 MB | estimated |
| Whole yard (r4 plan) | under 1.45 M | about 581 MB of 600 MB | estimated |

Lessons:

- **Textures, not triangles, are the binding limit.** Several elements alone carried 250-350 MB of 2K maps in Blender. The yard only fits because the export atlases and drops maps, at an estimated 581/600 MB.
  - Plan the atlas per element before dressing it.
  - Ten elements times 15 maps at 2K cannot ship.
  - Do not compress beyond the existing export precedent to make room; cut maps instead.
- **Measure every round.** Most builders reported "not measured" for 3+ rounds, so the budget check at the end would have been a surprise. Add the triangle and texture-MB print to the bench script so it comes free with each render.

### The bench look does not carry over to the phone

- **The bench was lit for judging, not for the phone.** It used an HDRI sky, a raised sun (via the `BENCH_SUN_ELEV`/`BENCH_SUN_ANGLE` options), a softer sun angle and extra sky fill. The phone scene keeps its own low sun and 8 m distance fog. Critic wins on bench light (softer shadows, lifted shadow value) need the same change in the yard bake, or the phone will not match. Several builders flagged this, and none could apply it.
- **The bench treeline, grass and HDRI are bench-only.** Fences, paths and the outbuilding all scored higher with them, but the phone yard does not have them. Decide early which context pieces ship (treeline ring, lawn scatter baked into the albedo) and build those in the yard, not in the bench.
- **"No baked look" was a tell in almost every round.** Critics kept asking for baked AO and indirect light (dark crib gaps, contact darkening under props), and the bench never baked them.
  - Bake AO and a lightmap on the bench for at least one round per element, so the critic judges what the phone will show.
  - Lightmap UVs for the skirt, rim, heap, blocks and mounds (compost_pit) were never made. Add them while modelling, not at export.

### Export risks found in the plan (none tested, because nothing ran)

- **Alpha cut-outs:**
  - Some leaf and grass cut-outs are dropped at export.
  - The kept ones lose their tint.
  - Grass cards, fir cards and leaf litter carry much of the realism gain, so check the cut-out path on one element before relying on it.
- **Mist is distance fog in the phone.** The critics wanted height-falloff ground mist (V77 "morning mist"). That needs a baked mist layer or a height term in the shader. Distance fog alone reads as the flat grey wash the critics marked down.
- **Shadows from off-screen casters get baked into the ground.** The tower shadow with no visible caster came from the ground image, so a re-bake with only the visible casters (the rest in a holdout or excluded collection) is needed. The phone bake will repeat the fault unless casters are listed on purpose.
- **Decimation may soften elements.** Run check_scene and the see-through test after decimating, and look at a 1600 px still before signing off.

### Overview camera on the phone (V75: about a 50 degree overview)

- On the portrait phone screen (1206 x 2622) at the fixed 50 degree tilt, **the yard's width limits the framing.** A sweep of every compass direction from -60 to 90 degrees in 10-degree steps found a best fill of 47% of frame height (at 10 degrees). Even with 2% side margins the fill reaches only about 50%. The critics' "70% fill" target is impossible without cutting content.
- Options left for Luke (nothing changed; default a):
  - a) keep the whole yard at 47% with misty forest above
  - b) leave the outbuilding out of the opening view (56%)
  - c) tilt more steeply than 50 degrees, which breaks V78
- The fill was worked out from the camera rule's own maths with no Blender run. Do this kind of check on paper first.

### Process lessons for phone runs

- **One lock, taken once.** The full-chain job should hold the heavy-job lock once for the whole chain: build, bake, look renders, export, phone post-processing, see-through test, check_scene and the 1600 px copies. That design was right. It was just queued behind a deadlocked job: a run script wrapped in `lock.zsh run` called `bench.zsh`, which takes the lock again. `FGC_WAIT` counts minutes. Make `take_lock` re-entrant (export the holder; skip the lock when the caller or a parent holds it).
- **Watchers that copy outputs need no lock.** The r5 mirror watcher copies r4 outputs once r4/DONE.txt appears. That is fine, but it means "r5" can be a copy of r4, not a new round. Name outputs by the code version that produced them.
- **Phone files untouched until a full run passes.** Correctly, nothing replaced the W44 yard in EngineLab/Resources/Engine/yard/ without a finished bake and checks. Keep that rule.

### Licences to settle before shipping

- All textures and models used are CC0 (Poly Haven and ambientCG; see LESSONS-forest-dressing.md for the list).
- The look references (Ian Capper, CC BY-SA 2.0; USVI, public domain) are for judging only and do not ship.

### Sheets

`exports/yard_w57/sheets/r2_yard_overview.jpg` and `r2_yard_eye.jpg` show the latest whole-yard frames on disk: the yard_overview_camera bench r2 of the W44-based yard, labelled as such. No W57 whole-yard round has rendered. The per-element bench pairs next to their references are `sheets/bench_<element>.jpg`.

- **Never nest lock.zsh (W57, 7 Nov).** The bench job took the shared heavy-job lock, and its own inner bench step then waited on the same lock. That held the Mac for 3 h, starved 13 queued jobs, and left all 12 benches and the whole yard unrendered from round 4 on. Rule: a script that runs under `lock.zsh run` never calls `lock.zsh` or run_heavy.zsh itself; check with `pgrep -lf "lock.zsh run"` for a parent and child pair holding the same lock.

### W63 field textures, no-Blender texture making (8 Nov 2026)


- **Making textures without running Blender.** Frame scoring, de-lighting, tiling and map export ran on ffmpeg plus numpy from Blender's bundled Python, with no Blender process. So no lock was needed, and other jobs' renders were not blocked.
- **Small sets fit the budget.** 250-900 px maps add little to the 600 MB phone texture budget, compared with the 4K CC0 scans.
- **One-chain-per-lock benches.** Each bench pass rendered old and new at the same cameras in one run (golden 1200x900, yard 603x1311 half-size portrait). Non-ground pixels differed by under 1/255, so the comparisons were clean.
- **Sheets under 400 KB** with PIL (Xcode's python3 has PIL 11.3 but no numpy), quality stepped down until the file fits.

## What failed
- **The local-materials skill's own map maker** (`make_maps.sh`, repair-albedo auto) smeared shadow blobs into bark and striped the granite, even on an input that already tiled. Use `scripts/make_maps_tiled.sh` (repair off) and tile before making the maps.
- **The half-shift offset blend** made the centre repeat at half the tile size. Use the continuation blend instead.
- **Height maps are 16-bit PNG (I;16).** A plain PIL `.convert("RGB")` clips them to white. Scale by 1/257 first. (The first contact sheet showed blank height maps because of this.)
- **A tiled detail on a big flat lawn shows its repeat from the overview camera** (yard p1 diagonal hatch). Two rotated copies mixed by a 1-2 m noise, plus a 2.6x macro copy, hid the repeat but did not raise the score.
- **Bench camera mismatch.** golden p1's new_v2 and matched80_v2 used a different framing from old_v2, so that pair could not be compared. Check that the cameras are identical before the critic runs.
- **System python3 has no numpy**, and the photo library's README did not list the folder. Both cost time. Note it in the card before starting.

## Rules for next time
1. Make the maps, then do a 2x2 tile check, then a contact sheet, all before any render. Seams and tiling are cheap to catch at this stage.
2. Load 16-bit maps through a scale step in any PIL or sheet script.
3. Render old and new in the same run, at the same cameras and with the same light, and diff the non-target pixels (aim for under 1/255) before asking a critic.
4. Phone-size judgement first: a full-frame sheet at about 400 px wide per view, then 2x crops only to explain a score.

- 8 Nov 2026 (W66, 27 Oregon stands in one night): lessons in .claude/skills/forest-dressing/references/LESSONS-W66.md. Short version: build a kit before its first stand; check "never in the open" during the build, not after; card foliage seen from behind fails see-through; the app passes 4 GB at 27 bundled stands, so load on demand.

### W57 yard run 2 (8 Nov 2026)


Run 2 built, baked and exported the whole W57 yard to the phone for the first time (yard round 1, Sun 8 Nov 08:04-08:28, commit 08bd380b on ls/v5-yard-art). Yard critic: worst 3, median 4. Yard round 2 did not run: the disk had 26-27 GB free, under the 30 GB rule.

### Measured (yard round 1)

| Check | Result | Budget / rule |
|---|---|---|
| Triangles | 1,448,281 (w57a 478k, cards 351k, ground_core 191k, w57b 240k) | 1.5 M: pass |
| Textures | 570 MB on the GPU, 201 MB of files, 33 files | 600 MB: pass, 30 MB headroom |
| Phone file size | yard_patch.usdz 363.6 MB (W44 was 187.9 MB) | none set: too big (see below) |
| scene.v3 checks (check_scene) | PASS | pass |
| See-through test | **FAIL**: 899,400 back-face hits, 31 holes (30 in the panoramas) | 0 |
| Bake coverage | w57b (paths, fences, outbuilding) 42.5%; others 91-100% | about 95% |
| Lightmap brightness (median) | garden 0.054, porch 0.050, buildings 0.048, w57a 0.063 | about 0.5-0.7 in sun |
| Wall time | build 41 s, bake 149-217 s, look 118 s, export 2 s, see-through 117 s | |

### What worked (keep)

1. **The full chain under one lock, run once:** build, bake, look renders, export, phone packing, check_scene, see-through and the 1600 px copies, in about 8 minutes once it ran clean. Run 1 never got this far.
2. **Per-element triangle cap ("water-filling") to 1.45 M** landed the yard under budget without hand-tuning.
3. **The segfault fix** (run-1 build crashed with exit 139: evaluated materials were written into the main meshes) and **the empty-bake fix** (the per-island UV margin was too big for about 100,000 islands).
4. **The W54 bird's-eye camera** taken directly from Home.swift on ls/v5-demo@508b2d22 (pitch -0.87 rad, heading 0.35 rad, vfov 60, 2.5 m margin), solved for 1206 x 2622, and stored in camera_rule.json with five eye-level stops and straight-line fly paths.
5. **The see-through test found real faults.** It names the meshes: bed_compost 257k, cottage 206k, compost_pit 171k and bed_manure 165k back-face hits.

### What failed (do not repeat)

1. **The bench look did not survive the bake.** The bench frames are sunlit with scanned trees. The yard frames of the same beds (v04-v07) are near-black, faceted shards: the median lightmap value under the garden is 5%, so the beds sit in baked shadow, and the triangle cut broke the woodchip chips and the stand mushrooms into flat triangles. **Judge the element after the yard's decimation and bake, not only on the bench.** Bench at 4.5 turned into yard at 3.
2. **Elements built as open shells.** Bed walls, heaps and the cottage have no back faces, so the phone (which culls back faces) shows through them. Doubling faces would break the triangle budget. Run 3: turn off back-face culling for the element groups in the scene file, or close the shells while modelling.
3. **Bake coverage of 42.5% on the w57b group** (paths, fences, outbuilding) was logged and still shipped. Gate the chain on coverage of at least 90% per group.
4. **A black void behind the garden gate** (top of v07_bed_compost) and **visible seams in the ground** (separate ground pieces, stair-stepped path edge at the stand). Use one terrain material with smooth, noise-feathered path and forest-edge masks, weld the tiles, and use a bake margin of 16 px or more.
5. **The W44 background and lawn were reused.** The far ground and lawn tile are still the old ones, so the overview's bottom half is the same flat lawn the critics marked down in run 1.
6. **Phone files were replaced while the see-through test failed.** Run 1's rule was "phone files untouched until a full run passes". The 08bd380b commit replaced yard_patch.usdz and yard_scene.json in EngineLab anyway, with the failure flagged in the message. Keep the W44 files until both checks pass, or put the new yard behind a switch.
7. **A 363.6 MB phone file in plain git (no LFS).** Each yard version adds a 190-360 MB blob. The app repo's .git is now 33 GB, and that is a large part of why the disk fell under 30 GB and blocked yard round 2. A 363 MB usdz is also too big for an app download.
   - Run 3: ship textures as compressed files at the existing export precedent, or split the usdz per area.
   - Keep yard builds out of git until they pass, and ask Luke before pruning git history.
8. **Disk not checked before the run.** The 30 GB rule stopped round 2 after the bench rounds had already used the time. yard_w57 alone holds 5.7 GB (yard2 2.1 GB, sources 1.6 GB, bench2 1.0 GB, bench 0.5 GB). Check free disk at dispatch and plan cleanup (old .blend1 files, bake/build .blend copies) into the chain.
9. **Missing texture warnings while packing** (w57a_lm, w57a_col, cards_lm, spray_atlas reported as "failed to resolve" before localisation). The final check said "missing []", so these look harmless, but nobody confirmed the textures on a phone.

### Run 3: the highest-value changes (most value first)

1. **Free disk first, then run.** About 4 GB is needed to reach 30 GB. The cheapest safe source is Blender backup files: `*.blend1` files over 10 MB under exports/ and wt-v5-yard-art/ add up to 5.2 GB (measured 8 Nov), enough on their own. They are automatic backups of the previous save, so deleting them loses nothing the chain needs. Git history pruning or deleting other jobs' exports needs Luke's yes.
2. **Fix light and geometry at the yard level, not the bench:** lift the garden lightmap (sun or sky so garden median is 0.4 or more), protect small detail (chips, mushrooms) from the triangle cut, and run the critic on the yard's own v04-v07 frames.
3. **Pass the see-through test** by turning off back-face culling for element groups in the scene file (no triangle cost), then re-run the test.
4. **One terrain:** a welded ground with feathered masks and a new lawn and forest edge (replacing W44), re-baked with every group at 90%+ coverage.
5. **Only replace the phone yard when check_scene, the see-through test and the critic all pass**, and keep the phone file under a set size (propose 200 MB).

### Sheets

`exports/yard_w57/sheets2/yard_r1_overview_and_stops.jpg` (W54 overview and five eye-level stops) and `yard_r1_viewpoints.jpg` (the 12 phone viewpoints) show what the phone now carries.

### W65 lab art (8 Nov 2026)
- 8 Nov 2026. Give every thing the player taps its own prim, with its origin where it moves from: the hinge for a door, the front bottom centre for a sliding rack, the base centre for a bottle or plate stack. Then the code moves the art's own prim and never cuts up a mesh. Write the node names in a STEP note for the code side.
- 8 Nov 2026. When the art adds a real part (a fridge door, a hollow body), remove the code's old mesh surgery and stand-ins (the fridge door cut, the procedural ground) in the same merge. Left in, they carve the new art or cover it.
- 8 Nov 2026. Put the roof and any overhead prims in their own list (`overhead_prims`) so the code can hide them when the camera is above the ceiling.
- 8 Nov 2026. A sky dome of radius 220 m needs a camera far clip of 250 m or more, or the edge of the sky shows black.
- 8 Nov 2026. Windows in a top-down view see the outside at a steep angle (lawn through a raised blind). Put a plain pale pane outside the glass that's only on while the camera is above the room, so the station views still see the real forest.
- 8 Nov 2026. A dark hollow modelled inside a cabinet may not draw behind an open drawer. Check the opening in a phone shot, not only in Blender.
- 8 Nov 2026. A tall eye height (1.85 m) puts the eyes about 0.8 m above a bench. To make a second tap feel closer, combine a small step in (about 0.2 m) with a narrower view (about 45 degrees) instead of moving the camera into the bench.
- 8 Nov 2026. With no photo of the real building, mark its colours as estimates [p] in the STEP note and the RESULT.

### W210 / W220 DNA machine parts (10 Nov 2026)
- 10 Nov 2026. Bake hinged parts in the pose the player sees most (closed), or bake both poses; a lid baked open leaves open-lid light on the closed machine.
- 10 Nov 2026. Rounded edges leave zero-area UV slivers; weld or drop them before the bake.
- 10 Nov 2026. A status light needs a glow colour or a flag that the game tints it, or it reads as a plain matte dome.
- 10 Nov 2026. A part the game writes on (label, screen) gets its own material and exact 0-1 UVs; prove the direction with a demo label on the sheet.
- 10 Nov 2026. Slot and well positions go in parts.json; say so in the card so a checker does not look for them in the USD.
- 28 Nov 2026 (W104). To bring back an older export (here D1S1 at game commit 084c6a0b), copy the blobs with `git show <commit>:<path>` and check each with `git hash-object` against `git ls-tree`; never re-export or recompress. Same blobs cost git nothing new. Keep its own sha256 list beside the folder (`floor_try.sha256`, paths relative to the folder).
- 2026-11-28 (W106): "game picture equal to the Blender picture" failed first because the game and the Blender close-up tool lit different meshes in colour: Blender gave every light map full colour, the game only the `ground_` floor tiles, and in W109d's set the `cards_leaf` litter cards are 84 % of the close-up floor. Before calling a gap "the look", find which prims fill the measured area (set Gain 0 on one prim at a time and count the black pixels), then check each one's light path in both renderers.
- 2026-11-28 (W106): with the cards in colour (`cardLight`) hue came inside 3 deg, but saturation (0.234 vs 0.288) and pink share (0.23 vs 0.36 at the same picture size) stayed out, and full colour on every mesh moved nothing. The rest is renderer-side (EEVEE vs RealityKit filtering), not light channels; it needs Luke's word on the margins or a phone still, not more light-map swaps. Fix round 2 brought the set in anyway behind the row (V175 on by default) and left the stills test red as the open stop.
- 2026-11-28 (W109g): 20 floor sets (326 files, about 3 GB) came in by W106's own mechanism, one folder per stand `fern_try/oregon_<stand>` inside the one `type: folder` resource, so project.yml, Beta/Release exclusion and build_check needed no new entry. Copy with `git ls-tree --name-only <commit> <dir>/` then `git cat-file blob <commit>:<path>` per file and check every file with `shasum -a 256 -c` against the blob list before building; all 326 matched first time. Rule: extend the switch's stand list and its per-stand folder check (`folderThere(stand:)`), never a second loader.
- 2026-11-28 (W109g): the game-against-Blender close-up passed for D2S3, D4S3 and D2S2 at once (hue 0.4-0.9 deg, sat 0.020-0.026, pink 0.005-0.014, green 0.000-0.004, eye 0.1 mm) because W106 had already found the card-light cause. The red step's numbers on today's files (hue 28.5 deg, eye 10 cm off) were the old set, not a fault. Rule: take the red numbers only as "the old files", and judge the look only once the new set is really loaded (check artDir first).
- 2026-11-28 (W109g): old growth D3S1 and alder creek D2S1 had no Blender close-up from the game's pose, so they were proven by checksums, finds and picks, memory and old-against-new stills only. Rule: when an art card makes sets for the game, render find 1's close-up from the game's pose for every stand kind and keep the pose json beside it.

### W114b yard in pieces (29 Nov 2026)
- 2026-11-29 (W114b): the whole card took 11 min measured (08:52 to 09:03 on the mini, start to commit), against the plan's 70 min [p]: inventory 2 min, split 8 s, checksum list and red copies 1 min, red and green proof runs 1 min (about 17 s each), the two app test suites 3 min 19 s under the lock (build plus 71 s of tests), writing the sheets the rest. Rule: a pxr-only re-pack with no Blender scene is a 15 to 20 min card, not 70.
- 2026-11-29 (W114b): splitting a 1 GB usdz by mesh with pxr takes seconds: copy the whole layer (`Sdf.Layer.TransferContent`), delete the other pieces' top prims and unused materials, and pack the pictures straight from the original zip's stored bytes with `Sdf.ZipFileWriter` in the original member order (`Art/engine/yard/tools/yard_pieces.py`). 1,069 MB into three pieces in 7.5 s; the proof (`yard_pieces_proof.py`) in about 17 s.
- 2026-11-29 (W114b): today's yard files already fail `usdchecker` (206 `varname` token-vs-string errors), so a check on its exit code alone is red on every file and its red run proves nothing. Compare each piece's errors with the source's own, and read the red run's fault lines, not only its exit code.
- 2026-11-29 (W114c): W114b's three yard pieces work in the game unchanged: structure + trees read in 49 to 52 % of the one file on the Simulator (the 63 % by bytes overstated it, the 51 % shape-time guess in W96 STEP-A held). A picture shared by two pieces (the ground light map) is held twice in memory because RealityKit makes one texture per file read; budget it (16.8 MB) or move the meshes that use it.
- 2026-11-29 (W109h): take the "today" stills on the base build BEFORE copying the new set in, because the old set leaves the app bundle with the swap. Name each still by the first 8 characters of the loaded set's patch sha256 (`D4S3_e3d3467e_view1.png` today, `D4S3_9506c140_view1.png` new), so the base run and the after run sit side by side with no environment variables or second test.
- 2026-11-29 (W109h): a passing proof stand does not carry the margin to its siblings. D4S3 and D5S3 matched W109e's Blender close-up (pink gap 0.128, 0.132), but D6S3 (0.187) and D9S3 (0.271) left the 0.165 pink margin with every other number inside. The game always draws less pink than Blender here (0.13-0.18 against 0.28-0.40), and it is not picture size: Blender scaled down to the game's 603 x 1311 moves pink by 0.015 at most. Gate every stand, hold the ones that fail, and keep their fixtures in the repo so bringing them in later is a one-line list change.
- 2026-11-29 (W109h): when a newer card replaces sets that an older card's test pins (W109g's 326-line fixture), overlay the newer fixture for the swapped stands inside the old test (one `swapped` list) rather than rewriting the old fixture. The same list is the switch between step 1 (one stand) and step 2 (the rest), so each step commits green.
