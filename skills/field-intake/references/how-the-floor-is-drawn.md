# How the game draws the new-growth floor

Source: `B/plans/PLAN-field-intake-1219.md` part 1, last block, copied word for word on Sat 19 Dec 2026 (W1070). The full account of how light reaches the screen is `B/skills-draft/ground-shadows/references/how-shadows-reach-the-screen.md`.

Short names: **B** = `Mushroom-Game/handoff/foliage/board` · **G** = `Mushroom-Game` · **NW** = `G/night-run/wt/newgrowth-wood` (branch `ls/newgrowth-wood`) · **LIB** = `~/YOUR-FOLDER/Field-Photos` (Luke's field library) · **SH** = `B/plans/PLAN-shadow-skill-1219.md`. "verified" = the plan run opened the file or measured it on Sat 19 Dec 2026. "GUESS" = not settled; the step that checks it is named. [p] = a placeholder until Luke or a measurement fixes it.

**How the game draws the new-growth floor (verified, read in NW; the full account is SH part 1)**
- One unlit shader: colour x light^2.2 x gain. `Kit/Resources/Materials/Baked.usda` line 8. Locked; sha256 starts 90a8e79e62b5 (checked 10:27, with PickV3.swift ed71b67de329 and PickV3Support.swift 75064f3a7399).
- The floor's light pictures are re-read in full colour: `Kit/Sources/Engine/FullColourLight.swift`, `prefix = "ground_"` (line 12), `cardPrefix = "cards_"` (17), `logPrim = "logs"`, `logTile = "logs_tile"` (22); `apply` (30), `read` (43), `swap` (65). `FungiV5/Sources/FloorColour.swift`, `applies` (28). The swap to the baked look: `Kit/Sources/Engine/ForestWorld.swift`, `BakedSwap` (339), `baked` (353), `visit` (367), `BakedLook` (432), `applyBakedLook` (705). Gain: `Kit/Sources/Engine/Spots.swift` line 63, `lightGain`.
- New growth's forest file: `FungiForage/Stands/oregon_D1S2/oregon_D1S2_patch.usdz`, 170,866,331 bytes, sha256 6aeb44137d83... Its scene file: "New growth, Forest road 1507", habitat `new_growth`, in Oregon; 1,488,000 triangles; 577.1 MB of pictures; `lightmap_max` 28.092; `exposure_stops` 0.75.
- The floor pictures inside it (measured on a scratch copy):

| Picture | Size | Mean colour (RGB) | Drawn by | Repeat (re-measured from the mesh's own colour coordinates) |
|---|---|---|---|---|
| `tile_moss.jpg` | 2048 x 2048 | 131 / 129 / 118, almost grey | mesh `ground_core_moss_001` | 2.000 repeats a metre: one repeat = 0.50 m wide, so 4,096 px per metre |
| `tile_litter.jpg` | 2048 x 2048 | 101 / 102 / 105, grey | mesh `ground_core_litter_001` | 0.500 repeats a metre: one repeat = 2.00 m wide, so 1,024 px per metre |
| `ground_core_lm.jpg` | 4096 x 4096 | 52 / 44 / 33, brown | both floor meshes, as the light picture | stretched once over the inner floor, 45 m across (x and z from -22.5 to 22.5 m): about 1.1 cm a dot |
| `logs_tile.jpg` | 1024 x 1024 | 128 / 128 / 128, pure grey | the `logs` mesh | not measured |

- So the floor's colour lives in the light picture; the tiles carry only pattern. forest-dressing SKILL.md line 348 (W102) says the same: "the floor tiles ... are colourless in every stand and all the brown lives in the light map". There is no `ground_core_col` picture in the file.
- Two things follow. (1) Changing floor colour at a log means changing `ground_core_lm.jpg`, the same picture the shadow work changes. (2) A tile cut from a photo must stay pattern only (near grey); its colour has to go into the light picture, or the colour is counted twice.
- Budgets in code: `FungiV5/Tests/W109gFernFloorsTests.swift` line 163 (1.5 M triangles and 600 MB); `FungiV5/Tests/W232GrowRoomTests.swift` line 59 (triangles only); `.claude/skills/realitykit-world/check_textures.py` line 12 (8192 px a side, 600 MB). The old-growth art caps, 1,488,000 triangles and 553.5 MB, are stated in `B/plans/PLAN-FOLIAGE-CYCLE-1216.md` line 89 and `B/RESULT-W1020.md` lines 29-30. GUESS that a tool enforces them (I did not read `tools_gold` on `ls/forest-fir-stubs`). Check: the first old-growth job of this skill reads it.

---

## What this means for a photo of Luke's (added by W1070)

- A tile cut from his photo must leave **as pattern only** (near grey, at the old tile's average brightness). Its colour goes into the light picture. Otherwise the colour is counted twice.
- Matching his photo's colour at a log means changing `ground_core_lm.jpg`, the picture the shadow work also changes. Both start from the same frozen input and one saved picture carries both.
- The game's rate at the surface sets how sharp his photo must be: moss 4,096 px per metre, litter 1,024 px per metre. See `shooting-for-textures.md`.
- The game line has moved since the plan was written: `origin/ls/v5-demo` was e34ceaa4a at 14:15 on Sat 19 Dec (V343). Read the head at the start of every card; do not copy a sha from this page.
