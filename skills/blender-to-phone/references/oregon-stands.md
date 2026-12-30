# Oregon stand generator (W18, mini)

Version 0.3, 6 Nov 2026 (moved out of SKILL.md in the W27 review, unchanged; the ETA is the W18 snapshot, re-measure before planning). Read with SKILL.md.

## The generator (W18, one command per map.v1 stand)
`zsh Art/maps/oregon/stands/tools/make_stand.zsh <stand id> [stages]` (default `tex build bake export look usd sheet check`).
Switches: `STAND_ROUND=round2` (stills folder), `STAND_COMPARE=round1` (before/after sheet), `STAND_ARGS=--quick` (1-minute
pipeline test, quarter textures, 8 spp; it overwrites tex/, so run a full `tex` after) or `--nopano`. Every Blender stage runs
under the shared one-heavy-job lock (wt-v5-rules lock.zsh, FGC_WAIT=240); lock wait and work per stage go to
`exports/oregon_stands/<id>/bake/_logs/times.tsv`. A stage re-reads the generator at start: never edit the tools mid-run.
- **Inputs**: the stand in `Art/maps/oregon/map.json` (map.v1: centre, footprint, core radius, habitat; ground = map.v1 `h()`
  from `derived/oregon_height_f32.raw`, never re-made, detail under 0.5 m), the habitat preset `Art/maps/oregon/stands/presets.json`
  (stems/ha, dead wood, understory cover, ground shares, spot shares), Luke's field photo sets (exports/alder_creek/bake_w12/fieldtex),
  and the finds table `HAB_FINDS` in tools/stand_finds.py (V41: a species only where a source says) with its kits (W10 / W20 USDZ).
- **Outputs**: `EngineLab/Resources/Engine/oregon_<id>/`: `oregon_<id>_patch.usdz`, `oregon_<id>_scene.json` (scene.v3, kind
  forest, `stand` = id, finds list), `oregon_<id>_spots.json` (30 spots, spots.v1 style), `oregon_<id>_<kit>.usdz` + `_stub.usdz` per
  find (stand USD frame, part pivot = break centre). Outside git: `exports/oregon_stands/<id>/` bake/ (blends, tex, stats.json,
  logs), pano/ (viewpoint panos + depth), `<round>/` (six stills, find stills, sheet, before_after, finds_sheet; the ledger is written
  per round).

| stage | does | measured (D1S1 round 2, Mac mini M4, Metal) |
|---|---|---|
| tex | bark tiles, spray / fern / leaf atlases, far wall, canopy gobo, ground detail tiles (1.0 / 0.8 m, 1024-1280 px/m), crown impostors | 18 s |
| build | trees, snags, logs, stumps, understory; near-camera relief raster (micro 2-8 cm, cushions, heaps, berms); Delaunay core ground; spots; finds placed + sight-line tested; objects + bake materials | 137 s (scatter 73, crowns + plants 20, spots 13, objects 12, relief 5, finds 2) |
| bake | core low-frequency colour x plant AO, mid / far / log colour, lightmaps (core 4096 = irradiance x colour / tile mean), finds (W10 / W20 rules) | 219 s (lightmaps 150, colour 44, finds 24) |
| export | patch USD (stand frame -> USD) + one part / stub USD per find | 2 s |
| look | brightness gain (Alder creek view-0 match), clearance survey on every glide, six stills + 2 per find, panos | 45 s (panos 14) |
| usd / sheet / check | phone materials, USDZ, scene.v3 + spots json / sheets / check_scene + check_spots | 5 s |
| **one stand pass** | | **425 s = 7.1 min**, lock waits 0-120 s seen |

What each habitat still needs (the build stops with `STOP ... has no model kit` or `STOP habitat ... has no finds table`):
- **old_growth** (D1S1, D3S1): has the kit and the finds row (Pacific golden chanterelle x2, blue knight x1).
- **new_growth** (D1S2, D2S3) and **timber_plantation** (D1S3): a size-class path (the presets give basal-area shares, not
  stems/ha), cut stumps from the clearcut, denser even-aged stems, thinner dead wood. Finds row from W20-CHOICE.md: chanterelle
  "young to old forests" (Pilz 2003 p. 33) for new growth, only a European plantation record for plantations; dark honey fungus has
  disease-activity sources (DecAID), not fruiting; blue knight has no stand-age source (V41's conifer reading needs Luke's yes per habitat).
- **alder_creek** (D2S1, D3S2): red alder (ALRU) trunk + crown kit, a creek channel and gravel bar cut into the DEM (still under
  0.5 m detail or a declared map.v1 exception), salmonberry / huckleberry cards. No sourced species yet (W20-CHOICE.md).
- **burn** (D2S2, D3S3): charred bark tiles, burned ground and ash, standing dead and fallen charred wood, fireweed cards. No
  sourced species yet.

ETA for the other 8 stands (measured time per step x steps left; basis below):
- Per stand with a kit: 3 passes (first pass + 2 critic fix rounds, as D1S1 needed) x 7.1 min = ~21 min machine, plus lock waits.
- Per missing kit: the old-growth kit took 65 min wall clock to write and first build (presets 12:30 -> first stand 13:35, 6 Nov)
  and ~40 min a critic fix round (round 1: 36 min; round 2 incl. finds: ~70 min, finds 48 of it); so a kit ~65 + 2 x 40 = ~2.3 h.
- D3S1 (old growth): 0.35 h. new_growth + plantation (3 stands, one size-class kit): 2.3 h + 3 x 0.35 h = 3.4 h. alder_creek
  (2 stands; the creek channel is extra scope, x1.3 [p]): 3.0 h + 0.7 h = 3.7 h. burn (2 stands): 2.3 h + 0.7 h = 3.0 h.
  **Total ~10.5 h wall clock on the one Mac mini, serial** (machine ~2.8 h of it: 8 x 3 x 7.1 min); it does not count waiting
  for the blind critic or Luke's species decisions for the finds rows, which can stop a stand.

### Lessons (W18 step 2, newest last)
- 2026-11-06: an unlit phone look can still take tiled detail with no app change: the low-frequency colour goes into the lightmap
  (irradiance x colour / tile mean) and a repeating photo tile becomes the colour; colour x lightmap^2.2 x gain is unchanged and
  the 4096 colour bake goes away (GPU 448 -> 452 MB with a 4096 lightmap and two 1024 tiles).
- 2026-11-06: add new relief after the viewpoints are chosen and draw every new feature from its own seed: the cameras and every
  tree, log and plant stay where they were, so before / after compares like for like.
- 2026-11-06: place a kit by the numbers it states, then check them: the chanterelle stubs' rounded, sunk bases passed a
  "torn face" test (lowest torn point 3 mm under the ground) until a torn face had to lie wholly above the old ground + 1 mm.
- 2026-11-06: a 10 cm cap is >= 25 px only within ~3.5 m at 1200 px / 70 deg: sort "open" candidates by distance (not toward a
  middle distance), and let another kit take the open role if none fits.
- 2026-11-06: never smooth a "must clear" correction with a moving average (log tops ended 2.8 cm over the ground); use a running
  max. And a patch script must parse before it writes the file (one lost indent broke the generator for a run).



## Update after the W18 no-clip step (6 Nov, mini; merged back after the W27 move)
The text below is the generator section as it stood at ls/v5-oregon-stands@5de36183, after the see-through stage was added. Where it differs from the section above, this one is newer (default stages now end `usd seethrough sheet check`; a pass is ~10.3 min with the see-through stage).

- `check_scene.py <forest>_scene.json` prints PASS (files present, contract scene.v1, budgets, no zero numbers).
- Pick log and bracket land at their game positions (Alder creek: bracket USD z 1.40-1.62 = game z -1.51).
- Pore normal below -0.9, top positive, width 8-22 cm, all measured in the build log.
- No black objects: zero-area UV triangle count per object before baking; lightmap means not ~0.01.
- Mode B vs mode A luminance from the same camera within ~5 %.
- Stills: patch from viewpoint 0, pick log with bracket, bracket underside, match_0000.

## Oregon stand generator (W18, one command per map.v1 stand)
`zsh Art/maps/oregon/stands/tools/make_stand.zsh <stand id> [stages]` (default `tex build bake export look usd seethrough sheet check`).
Switches: `STAND_ROUND=round2` (stills folder), `STAND_COMPARE=round1` (before/after sheet), `STAND_ARGS=--quick` (1-minute
pipeline test, quarter textures, 8 spp; it overwrites tex/, so run a full `tex` after) or `--nopano`. Every Blender stage runs
under the shared one-heavy-job lock (wt-v5-rules lock.zsh, FGC_WAIT=240); lock wait and work per stage go to
`exports/oregon_stands/<id>/bake/_logs/times.tsv`. A stage re-reads the generator at start: never edit the tools mid-run.
- **Inputs**: the stand in `Art/maps/oregon/map.json` (map.v1: centre, footprint, core radius, habitat; ground = map.v1 `h()`
  from `derived/oregon_height_f32.raw`, never re-made, detail under 0.5 m), the habitat preset `Art/maps/oregon/stands/presets.json`
  (stems/ha, dead wood, understory cover, ground shares, spot shares), Luke's field photo sets (exports/alder_creek/bake_w12/fieldtex),
  and the finds table `HAB_FINDS` in tools/stand_finds.py (V41: a species only where a source says) with its kits (W10 / W20 USDZ).
- **Outputs**: `EngineLab/Resources/Engine/oregon_<id>/`: `oregon_<id>_patch.usdz`, `oregon_<id>_scene.json` (scene.v3, kind
  forest, `stand` = id, finds list), `oregon_<id>_spots.json` (30 spots, spots.v1 style), `oregon_<id>_<kit>.usdz` + `_stub.usdz` per
  find (stand USD frame, part pivot = break centre). Outside git: `exports/oregon_stands/<id>/` bake/ (blends, tex, stats.json,
  logs), pano/ (viewpoint panos + depth), `<round>/` (six stills, find stills, sheet, before_after, finds_sheet; the ledger is written
  per round).

| stage | does | measured (D1S1 round 2, Mac mini M4, Metal) |
|---|---|---|
| tex | bark tiles, spray / fern / leaf atlases, far wall, canopy gobo, ground detail tiles (1.0 / 0.8 m, 1024-1280 px/m), crown impostors | 18 s |
| build | trees, snags, logs, stumps, understory; near-camera relief raster (micro 2-8 cm, cushions, heaps, berms); Delaunay core ground; spots; finds placed + sight-line tested; objects + bake materials | 137 s (scatter 73, crowns + plants 20, spots 13, objects 12, relief 5, finds 2) |
| bake | core low-frequency colour x plant AO, mid / far / log colour, lightmaps (core 4096 = irradiance x colour / tile mean), finds (W10 / W20 rules) | 219 s (lightmaps 150, colour 44, finds 24) |
| export | patch USD (stand frame -> USD) + one part / stub USD per find | 2 s |
| look | brightness gain (Alder creek view-0 match), clearance survey on every glide, six stills + 2 per find, panos | 45 s (panos 14) |
| usd / sheet / check | phone materials, USDZ, scene.v3 + spots json / sheets / check_scene + check_spots | 5 s |
| seethrough | the phone see-through test (tools/seethrough_test.py, back faces culled like the app) from every viewpoint, glide sample, find close-up, viewpoint -> find glide and free look (+ spot close-ups, advisory); **fails the stand (rc 3) on any solid back-face hit or under-ground ray** | 191 s (D1S1 round 3) |
| **one stand pass** | | **615 s = 10.3 min** with seethrough (round 2 without it: 425 s), lock waits 0-420 s seen |

What each habitat still needs (the build stops with `STOP ... has no model kit` or `STOP habitat ... has no finds table`):
- **old_growth** (D1S1, D3S1): has the kit and the finds row (Pacific golden chanterelle x2, blue knight x1).
- **new_growth** (D1S2, D2S3) and **timber_plantation** (D1S3): a size-class path (the presets give basal-area shares, not
  stems/ha), cut stumps from the clearcut, denser even-aged stems, thinner dead wood. Finds row from W20-CHOICE.md: chanterelle
  "young to old forests" (Pilz 2003 p. 33) for new growth, only a European plantation record for plantations; dark honey fungus has
  disease-activity sources (DecAID), not fruiting; blue knight has no stand-age source (V41's conifer reading needs Luke's yes per habitat).
- **alder_creek** (D2S1, D3S2): red alder (ALRU) trunk + crown kit, a creek channel and gravel bar cut into the DEM (still under
  0.5 m detail or a declared map.v1 exception), salmonberry / huckleberry cards. No sourced species yet (W20-CHOICE.md).
- **burn** (D2S2, D3S3): charred bark tiles, burned ground and ash, standing dead and fallen charred wood, fireweed cards. No
  sourced species yet.

ETA for the other 8 stands (measured time per step x steps left; basis below):
- Per stand with a kit: 3 passes (first pass + 2 critic fix rounds, as D1S1 needed) x 7.1 min = ~21 min machine, plus lock waits.
- Per missing kit: the old-growth kit took 65 min wall clock to write and first build (presets 12:30 -> first stand 13:35, 6 Nov)
  and ~40 min a critic fix round (round 1: 36 min; round 2 incl. finds: ~70 min, finds 48 of it); so a kit ~65 + 2 x 40 = ~2.3 h.
- D3S1 (old growth): 0.35 h. new_growth + plantation (3 stands, one size-class kit): 2.3 h + 3 x 0.35 h = 3.4 h. alder_creek
  (2 stands; the creek channel is extra scope, x1.3 [p]): 3.0 h + 0.7 h = 3.7 h. burn (2 stands): 2.3 h + 0.7 h = 3.0 h.
  **Total ~10.5 h wall clock on the one Mac mini, serial** (machine ~2.8 h of it: 8 x 3 x 7.1 min); it does not count waiting
  for the blind critic or Luke's species decisions for the finds rows, which can stop a stand.
  No-clip update (6 Nov, STEP-W18 step 3): a pass is now 10.3 min with the see-through stage, so machine time is ~4.1 h
  (8 x 3 x 10.3 min) and the serial total ~11.8 h.

No-clip rules the generator now keeps (STEP-W18 step 3): every tube it makes is closed at both ends when made (caps reuse the
rim's texels); stumps and snags are sunk 20 cm under the lowest ground with a 15 % flare and a closed bottom; a log end ring
never folds past the next ring; card faces seen only from behind are turned round and faces seen from both sides get a reversed
twin, ranked by back view under the 1.5 M budget (`card_sides`); the look stills cull back faces; red belt log spots are
`bracket: true` on `log_side` spots (V43, C3), `spots.bracket_log_spots` per stand (default 4).

### Lessons (W18 steps 2-3, newest last)
- 2026-11-06: an unlit phone look can still take tiled detail with no app change: the low-frequency colour goes into the lightmap
  (irradiance x colour / tile mean) and a repeating photo tile becomes the colour; colour x lightmap^2.2 x gain is unchanged and
  the 4096 colour bake goes away (GPU 448 -> 452 MB with a 4096 lightmap and two 1024 tiles).
- 2026-11-06: add new relief after the viewpoints are chosen and draw every new feature from its own seed: the cameras and every
  tree, log and plant stay where they were, so before / after compares like for like.
- 2026-11-06: place a kit by the numbers it states, then check them: the chanterelle stubs' rounded, sunk bases passed a
  "torn face" test (lowest torn point 3 mm under the ground) until a torn face had to lie wholly above the old ground + 1 mm.
- 2026-11-06: a 10 cm cap is >= 25 px only within ~3.5 m at 1200 px / 70 deg: sort "open" candidates by distance (not toward a
  middle distance), and let another kit take the open role if none fits.
- 2026-11-06: never smooth a "must clear" correction with a moving average (log tops ended 2.8 cm over the ground); use a running
  max. And a patch script must parse before it writes the file (one lost indent broke the generator for a run).
- 2026-11-06 (W18 no-clip): D1S1 passed every still and failed the phone emulation (510 solid back-face hits, 5 under-ground
  rays). The holes were not the stumps but the open ends of floor-litter twigs and cones, snag tops and vine maple stem tips:
  close every tube when the generator makes it, and let the `seethrough` stage fail the stand rather than trusting stills.
- 2026-11-06 (W18 no-clip): two-sided cards would have cost +200 k triangles with 30 k of budget left. Turn faces seen only
  from behind (free, 103 k faces), twin only faces some eye sees from both sides, and rank twins by back view (area x cos /
  distance^2) under the budget: 45 % of the candidate triangles gave 98 % of the back view and cut card back rays by 98 %.

## Lessons (newest last)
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


## Update after W19 (6 Nov, mini): size-class kit, species file, D1S2 + D1S3
Newer than everything above. STEP-W19.md has the full record.
- **Finds** come from `handoff/v5/board/species/v5-species.json` (species.v1), read at every stage start; its sha256 is in
  each scene json (`species`) and spots json (`species_sha256`). `yes` = each of the species' kits once (`SPECIES_KITS` maps
  species -> kit only), `if_logs` = red belt log spots (`bracket: true`), `unclear` / `no_source` = off. A `yes` species with no
  kit or no passing spot goes to `species.no_kit` / `species.not_placed` and the stand goes on (no STOP).
- **Wood finds** (dark honey fungus, W20 kit, scene kind bracket, pores_down): one flat wood spot (stump top first, else a
  log top, lean <= ~20 deg [p]) is reserved among the 30; the clump sits on the wood by its base pad (no pad point above the
  wood, centre 0.5-12 mm in [p]); torn faces = union over its 6 stems; the kit's bark decal is not used on another host.
- **Size-class path** (`SIZE_CLASS`: preset has `trees.by_dbh_per_ha`): new_growth and timber_plantation. Stems from dbh
  classes x basal-area shares, LANDFIRE stand height, legacy clearcut stumps (8/ha [p]), small suppression snags filling
  the preset snag basal area, big-log volume share, saplings (new growth), understory `group` entries with a [p] shrub
  split; all rules in presets.json with `"p": true`.
- **Generic no-clip fixes**: far wall exported again; mid ground edge snapped to the far ground; 0.3 m seam skirts; every
  trunk closed. D1S1 (built before them) still lacks the wall until it is rebuilt.
- **Measured** (Mac mini M4, Metal, no lock waits): one stand pass with see-through = 9.4 min (D1S2: tex 17, build 65,
  bake 221, export 4, look 54, usd 4, see-through 199 s); the new kit took 51 min wall clock to write and pass its first
  stand (4 D1S2 passes). What each remaining habitat still needs: alder_creek (red alder kit + creek channel) and burn
  (charred kit); new growth (D2S3) and plantation stands now have their kit.


## Golden stand round 1 (6 Nov, mini; V72)
- New generator parts on ls/v5-oregon-stands: `tools/trees_golden.py` (full-crown species trees, LODs), `tools/stand_golden.py` (golden textures and floor), `tools/golden_sheet.py`; texture sets in `Art/maps/oregon/stands/tex_golden/` (full maps outside git in exports/golden/tex with a sha256 list).
- Budgets at r1: 1,497,000 triangles of 1.5 M (new trees 350,654), textures 498 MB GPU of 600. The tree LOD radii (9 m full, 20 m simple) were set by the triangle budget, not by look.
- One pass is about 11.9 min (was 9.4-10.3); 5 passes to clear see-through.
- See-through now also refuses a find spot whose camera glide passes through a solid (a redcedar trunk did). Side effect in D1S1: the dark honey fungus has no passing spot and is not placed.
- Near-LOD spray cards lost their texture in the USDZ at v0 (flat green quads): check one exported spray in the USDZ look stills before a full pass.
- Round 2 (7 Nov): `trees_golden.py` API: `Clearance(views, glides)`, `add_to_stand(..., clear=C, d=dist_to_path, eye_z=...)` (detail by 3D distance to crown and limb), `place_big_firs(views, trees, glides, rng, ground)`. Triangles 1,497,000 of 1.5 M (trees 340,088), textures 553.5 MB of 600. One pass about 13.4 min.
- The see-through test now re-casts each failing ray 4 times 0.02 mrad off and counts a failure only if all 4 repeat (edge grazes on 6 mm limbs and 12-sided trunks). Reversible manager default; revert the test edit in 2339ec20 to undo.
- Find placement: trying 40 wood hosts instead of 12 found the dark honey fungus a down-log spot with a clear camera glide.
- Round 3 (7 Nov): new modules `bark_golden.py` (`mark`, `retile`, `displace`, `base_skirt`, `material`; calibration saved in the module) and `floor_golden.py` (14 hooks in stand_gen.py). Look gain pinned with `G_GAIN_PIN` (None restores the auto match). Budgets at the limit: 1,497,000 triangles (trees 429,028), 563.5 MB textures. 4 passes to clear see-through (the floor agent never ran it: every fix agent must run see-through on its own sandbox).

## Golden round 5 (7 Nov)
- Benches beat full rebuilds for iteration speed (~10 min vs ~15 min per pass, and only the element changes) but the bench critic must compare against r3/r4 frames at the same cameras, and only winners integrate.
- See-through: under-ground rays that slip through the shared edge between two ground pieces now get the same 4-ray 0.02 mrad recheck as solid rays (reversible; raw counts stay in the report).
- The dark honey fungus needs a level log top with a clear glide; long dead limbs from about 0.5 m up block every candidate. Branch form "r5" (no long dead sticks) likely frees it.
- Budgets at the limit: 1,497,000 triangles, 557 MB textures. Redcedar bark at 512 px wide paid for the moss-in-bark band texture.
