# Bring a new find into the engine (checklist)

Version 0.2, 6 Nov 2026 (W27 review; 0.1 from the red belt W1/W9 and the chanterelles W10/W13). In FungiV5 the Oregon stand generator (blender-to-phone, W18) does steps 3-7 for every stand; species go only where a source says (V41), the red belt on dead logs with its own chance per log spot (V43), and the rules (game-rules) decide which spots fruit. Linked from pick-feel, break-line, realitykit-world, forest-dressing, blender-to-phone and fungi-mushroom-builder.
Rules for every step: no invented fungus facts (sizes, colours, attachment from the species profile, quoted); drawing and tuning numbers marked [p]; sound off; locked files untouched (Pick v3 V26, Pick v2 CODEBOOK); one heavy job at a time.

| # | Step | Skill | Done when |
|---|---|---|---|
| 1 | Species profile with quoted sources | fungi-species-profile | `validate_profile.py` passes |
| 2 | Species model (USDZ) | fungi-mushroom-builder | its checks pass; critic run |
| 3 | Place it in the forest at true size and bake it in the forest light (bracket: on a log, pores down, level with the ground, C3; ground: on litter) | blender-to-phone | in the patch, baked, under budget |
| 4 | Visibility: "open" or "near_cover", never inside a fern; about 1 in 3 open; first-hit rays from every viewpoint -> `visibility_check` with `best_view` | forest-dressing | `visibility` and `visibility_check.best_view` set |
| 5 | Break line split: `file` (origin on the break centre), `stub_file` (baked in the same light), `break` {x,y,z,nx,ny,nz} in the game frame (x east, y up, z north), n = the pull direction out of the host | break-line | both parts close; torn faces judged at 15-18 cm |
| 6 | scene.v2 `finds` entry: file, stub_file, kind ("bracket" with pores_down and 8-22 cm, or "ground"), species, spot, x, y, z, width_cm, break, visibility, visibility_check | break-line / contract scene.v2 | `python3 contracts/check_scene.py <scene.json>` PASS on the EngineLab copy; sha256 of every file matches the delivery mail |
| 7 | Copy into `EngineLab/Resources/Engine/<forest or oregon_id>/` (a folder resource, byte for byte; FungiV5 bundles the same folders) | realitykit-world | `xcodegen generate`; builds |
| 8 | Pick v3 hookup in `ForestWorld` (Kit): kind "ground" loads by itself (`loadGroundFinds`: pivot = break, out = break normal, stub nil because it is always shown). A second bracket or a new kind needs its own branch (the red belt's `finishBracket`: stub shown only after the pick). Name the entity with "find", "bracket" or "mushroom", or ClipCheck counts it solid. | pick-feel | the find shows in `w.finds` |
| 9 | Close pose: bracket = 45 cm out, turned round from straight out of the log and raised (red belt -35 deg, 25 deg); ground = 45 cm on the side of `best_view`, 40 deg up, per-find turn in `ForestWorld.groundAzimuth`. Opens at `closeFov` 80. Approach point 1.2 m back, 35 cm up. Survey any new angle first: `-only-testing:'EngineLabTests/closePoseSurvey()'` | realitykit-world step 7 | chosen cell has 30 cm+ clearance and a clear line of sight |
| 10 | Clipping test: raise the `w.finds.count == N` expectation in `ClipTests.noGlideEntersTheGroundLogsStumpsOrTrees`, run it and `findGlidesLookAtTheFindInTheSecondHalf` | realitykit-world | no sample within 8 cm of a solid on every glide (view<->find, find<->find); every close pose sees its find; under 1 deg off the find for t >= 0.6 |
| 11 | Rim and visibility on screen: the find must load under `shared` with PBR + baseColor texture, so `applyBakedLook` gives it the Baked graph (no Baked graph = no rim). Frame-grab the held pull (pick-v3-details.md) | pick-feel | rim visible on the find only; find framed at the close view |
| 12 | Tests: a touch test like `testPickV3Chanterelles` / FungiV5 `testChanterelles` (`-find k`, `-freshSave`, `-stand <id> -allFinds`, pull past 120 pt, expect "picked"); check_pick.py PASS on that find's log; all unit tests | pick-feel | all pass in the iOS 27 Simulator |
| 13 | Proof for Luke: before/after close-ups, a blind look critic on the close-up, his own play on the phone | grill-session | his words logged in pick-feel Lessons |

Bracket on wood vs ground mushroom, the differences that matter:
- Break: bracket inside the mushroom 4-17 mm out from the bark (W9), tissue left on the log; ground a few mm to ~1 cm up the stem, a clean stem-base break, litter in the stub file (V19: "Don't even add that" for lifted moss and soil).
- Pull direction: bracket = out of the log, tilted (red belt: 33 deg up); ground = up the stem (chanterelle n ~ (0.09, 1.00, -0.01)).
- Close pose: bracket from beside the log (straight out clipped the next log, W8); ground from its best viewpoint, higher up (an upward break normal gives no horizontal "out").
- Stub: bracket's shows after the pick; ground stub always shows.
- Everything else (the curve, every cue, the pop, the flight) is the same. A cue never gets its own curve per species.
