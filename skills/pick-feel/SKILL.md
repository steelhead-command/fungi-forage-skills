---
name: pick-feel
description: "The full Pick v3 recipe (V18/V21): one tension curve 0..1 that drives every pick cue (jelly stretch, bend, shake, sound, stress blur, dark edges, push-in, rim light, haptics), tap-to-glide from far views, a poke on a close tap, drag in any direction, the pop at the break line and the flight to the basket, the tension log + check_pick.py, frame-grab verification in the Simulator, the blind feel critic, and how to bring a NEW find (bracket on wood or ground mushroom) into the engine. Use when building, tuning, rebuilding or extending a pick, adding a species to EngineLab, or when anyone says feel, anticipation, tension, juice, haptics, jelly, pull, pop, rim light, poke, or wants a pick scored. Pick v3 is LOCKED (V26): build around it, never retune it without a side-by-side and Luke's OK. Not for lab or grow-room touch rules (V31: those get their own, no anticipation) or for looks (realism critic)."
---

# pick-feel

Version 0.3, 6 Nov 2026 (MacBook, W27 skill review). 0.1 W8 (5-6 Nov); 0.2 W13, rim, close view, poke; 0.3 folds W8-W23 lessons, adds the V26 lock, V30/V31 scope and the FungiV5 paths.
Code (ls/v5-demo): `Kit/Sources/Pick/PickV3.swift` (feel numbers `PickV3Feel`, cues `PickV3Cues`, curve `TensionV3`, `PickV3`, `PickHaptics`), `PickV3Support.swift` (Core Haptics, `TensionLog`, `TapAim`), `PickPop.swift` (Pick v2-in-3D pop numbers and maths it needs), `Kit/Sources/Engine/ForestWorld.swift` (finds, close poses), `Kit/Sources/Play/ForestPlay.swift` (`onPick` to the rules), `Kit/Resources/Materials/Baked.usda` (rim). Apps: FungiV5 (the demo) and EngineLab (the test bench).
More detail: `references/pick-v3-details.md` (entity chain, pop timeline, haptics, launch flags, frame-grab recipe). New species: `references/new-find.md`.

## Rules (quoted; DECISIONS-V5 and Luke's notes)
- **V26 lock**: "Great. Pick v3, perfect." Pick v3 is the game's pick, "Locked like Pick v2 was: no retune without a side-by-side and Luke's OK." Lock sha256 prefixes: ed71b67de329 PickV3.swift, 75064f3a7399 PickV3Support.swift, 90a8e79e62b5 Baked.usda. Every card that touches the forest re-checks the three hashes and runs check_pick.py; any change to them (or to a number in this file's tables) is a side-by-side for Luke, never a quiet edit.
- **V30**: "We don't even need V2 in the demo. Just make it all V3." Anticipation on forest picks only. Pick v2 lives only in the old app (its files are locked by CODEBOOK; never edit PickFeel.swift, PickFX.swift, ForestScene.swift, pick_*.caf, the rarity lines in Looks.swift).
- **V31**: "Every different type of interaction will have different touch rules, so we're just going to keep the forest harvest with the mushroom having the anticipation as just the harvest animation." So the tension curve below is the forest harvest only; lab and grow-room actions get their own plain touch rules and never borrow the curve.
- V21: "consistently have the same sort of anticipation themes throughout the whole game, through every single mushroom interaction": one tension curve every cue follows, a check script, a blind feel critic, and Luke's own score (the real target). Haptics with an off switch.
- V18: pull in any direction, "Minimal jelly effect, though, but does have a jelly effect". Dark edges "Just a little bit stronger ... It should just be subconscious". Wrong tap: "A small nudge, a soft tick, and a ripple." No picking from far views: a tap on a find glides in close. No clipping on any glide.
- V23: "the user should need to have continual pressure on the mushroom in order to pick it ... A tap should just have a tap effect on the mushroom." Close view at "max pinch out". Lookbook: "A Rim ... Let's go with A for now"; the orange glow "looks crude" and is gone.
- V19: a bracket "breaks inside the mushroom, leaving mushroom tissue on the log"; a ground mushroom breaks "off clean at the stem base".
- Sound off in every test and recording (`-silent`). No invented fungus facts in pick text. Never launch on Luke's phone unless he says it is free.

## The interaction (Pick v3)
1. **Far view, tap on a find** (ray within the find's radius + 2.5 deg slack, `TapAim.hits`; the nearest enabled find wins): glide to that find's close pose (2.2 s, bending through its approach point, looking at the find from t 0.3 to 0.6 on). Never picks.
2. **Wrong tap** (rock, fern, log): camera nudge 0.7 deg toward the tap and back in 0.3 s, a soft tick, a ripple ring where the finger landed, haptic tap (0.2, 0.8). Nothing lost.
3. **Close** (not gliding and under 0.9 m, `PickV3Feel.closeEnough`), **tap on the find = poke**: tick, haptic tap (0.3, 0.6), jelly kick 4.0 (about 0.06 stretch, settles in 0.3 s). Never picks.
4. **Close, press and drag on the find, any direction**: Pick v3 runs the tension curve below. Lift before the full 120 pt: it springs back (let go). Lift after 120 pt: it still comes away (committed).
5. **Pop** at the top: the find leaves at its break line, the stub stays, every cue eases off over 0.3 s (u^2; never a 1-frame cut, never a slow linear fade), then the hit-stop, launch, half turn, hang and flight to the forest basket (top right). At landing `onPicked` -> `ForestPlay.onPick(k)` hands the find to the rules (V32 loop: forest basket -> storage basket). Put back (`reset`) returns every find.
The Pick button and VoiceOver run the scripted pull (target 0 to 1 in 1.0 s, pop at about 1.1 s); from afar the button glides in first.

## The tension curve (`TensionV3`; all numbers [p])
- Target = distance pulled in any direction / 120 pt, capped at 1. Direction never matters (V18).
- Tension chases the target at most 1.15 per second and 0.12 per frame, and falls at 5 per second: a fast flick still takes about a second; a hitch never jumps the curve.
- At the top (>= 0.97 with the target still there) it holds 0.12 s (the hush), then pops.

## Which cue follows it how (`PickV3Cues.from` + `PickV3.step`)
| Cue | From tension T | Note |
|---|---|---|
| Jelly stretch | spring (response 0.16 s, damping 0.5) chasing 0.32 T^1.2 along the pull, volume kept (across = 1/sqrt(1+s)); halved under Reduce Motion | 0.14 and 0.22 were invisible on a 15 cm bracket at 45 cm; if Luke asks for more give, raise jelly first |
| Bend | 9 deg x T^2 about the break line toward the finger (axis = out x pull) | the find visibly gives |
| Lean | 1.2 cm x T toward the finger | |
| Shake | 2.0 deg x T^2, 18 Hz roll about `out`; in the hush x3 at 20 Hz (the shiver) | v2 2.5 deg |
| Sound | strain loop volume 0.35 T, pitch (140 + 180 T) / 140; ducked to 5 % in the hush | Pick v2's sound files; pop, puff, chime, land unchanged |
| Stress blur | 0.25 x smoothstep((T - 0.1) / 0.8), a frosted ring round the edge, clear centre | SwiftUI material; over 0.3 opacity it reads as grey fog |
| Dark edges | min(0.9, 0.78 T^2) | v2 0.7 T^2, max 0.85 |
| Push-in | fov / (1 + 0.12 T^2) | v2 0.10 |
| Rim light | Rim = 0.7 T^1.5 on the picked find's materials only | lookbook A, below |
| Haptics | continuous: intensity 0.08 + 0.52 T^2, sharpness 0.2 + 0.4 T (sent when either moves 0.02) | Core Haptics; debug switch "haptics"; none in the Simulator |
| At the pop | every cue x u^2, u = 1 - age / 0.3 s; push-in kick +0.04 gone in 0.12 s, then a -0.02 dip to 0.45 s; jelly recoil -0.14; 16 crumbs + 6 spore puffs at the break; haptic snap (1.0, 1.0) + 0.05 s (0.45, 0.35) | |
| After the pop | Pick v2's hit-stop 0.05 s, launch 0.28 s up 0.6 x 21 cm with a half turn, hang 0.12 s, flight 0.4 s to the basket shrinking to 0.35, camera shake 4.5 pt for 0.2 s; land tap (0.3, 0.6) | launch x0.6 keeps it under the status bar |
A new forest pick (another species, later the knife) keeps this table: change the target (what the finger does) and the pivot, never give a cue its own curve. Lab and grow actions do not use it (V31).

## Rim light (lookbook A, d050fcb4)
- Why in the shader: the baked world is drawn unlit (realitykit-world), so a scene light cannot show on the find. `Baked.usda` has `Rim` (0), `RimPower` (3), `RimColour` (1, 0.92, 0.76): rim = Rim x (1 - |N.V|)^3 x RimColour, added after the fog (node `WithRim`).
- `PickV3.setRim` sets `Rim` on the picked find's ShaderGraphMaterials only (walks its children), skipping changes under 0.01 (each set rewrites the ModelComponent). It follows the pop ease to 0 and is reset at landing and Put back. A find whose materials are not the Baked graph shows no rim: check that the find loaded under `shared` with PBR materials so the baked swap takes them. A scene light shows nothing in the unlit world.
- Phone cost of the other lookbook looks (W11, if Luke ever revisits): B cheapest, A and E cheap, D cheap with the built-in particle emitter, F cheap only if every material shares one "world colour", C the most work (strands rebuilt each frame).

## Close view (5c3ec46f)
- Every close pose opens at `ForestWorld.closeFov` = 80 deg, the pinch limit (`Rig.zoom` 20-80), Luke's "max pinch out". Only the field of view changed; the camera position is the same, so the clipping survey still holds. From the close view you can only pinch in.
- Close poses: bracket 45 cm out, 35 deg round (-35) and 25 deg up from straight out of the log; ground finds 45 cm out on the side of the scene.json `best_view` viewpoint, 40 deg up (per-find turn in `ForestWorld.groundAzimuth`). Approach point 1.2 m back along the line of sight and 35 cm up. Details and the survey: realitykit-world step 7.

## Tension log (debug only)
Launch with `-pickLog` (or the debug panel's "log" switch). Each pick writes `Documents/pick-logs/pick_<style>_<ms>.json` and `last_<style>.json`: per frame `t`, `phase`, `cues` {tension, stretch, shake, pitch, volume, blur, edges, zoom, haptic, sharpness, rim}; events touch, pop, land, letgo, end:<how>.
Fetch: `D=$(xcrun simctl get_app_container <sim id> <bundle id> data)/Documents/pick-logs` (FungiV5 com.thundergrouse.fungifriends since W41, com.thundergrouse.fungi.v5 before, EngineLab com.thundergrouse.enginelab).

## Check
`python3 .claude/skills/pick-feel/scripts/check_pick.py "$D"` (newest log per style; `--all`; `--cues a,b`). Pass: touch to pop 0.8-1.5 s; no frame jump over 0.15 from touch to pop; tension >= 0.95 in the 0.3 s before the pop and the pull's highest point, <= 0.5 at pop + 0.4 s; every cue (stretch, shake, pitch, volume, blur, edges, haptic, rim) moves and follows the tension (Pearson r >= 0.6 on |cue|, ramp below 0.97).
The 0.15 jump limit counts only touch to pop, and "follows" is measured below 0.97, so the hush's sound duck does not count (by design).
Unit tests `EngineLab/Tests/PickV3Tests.swift` (flick never jumps, let go never pops, every cue rises, tap ray, scripted pull pops and leaves the stub, stretch in any direction, scene.v2 two-part bracket, `aTapPokesButNeverPicks`). Touch tests `EngineLab/UITests/TouchTest.swift`: `testPickV3` (far tap glides, wrong tap nudges, pull down-left picks, one log), `testPickV3Chanterelles` (`-find k`, pull up), `testRecordPicks` (clean run for the critic). FungiV5: `FungiV5/UITests/ForestTouchTest.swift` (`testForest`, `testChanterelles`), `LoopTouchTest`.
Touch-test flags: `-freshSave` on every test that picks (a picked find stays gone after relaunch once the app saves), `-stand D1S1 -allFinds` to force every placed find to grow (V41/V43 leave a species out of some stands), `-clean` (no debug labels; they leaked variant names into a recording), `-silent`.
Run: `FGC_WAIT=120 zsh <newest branch>/.claude/skills/fungi-game-check/scripts/lock.zsh run <job> xcodebuild test -project MushroomGame.xcodeproj -scheme FungiV5|EngineLab -destination 'platform=iOS Simulator,id=<sim>' -derivedDataPath build [-only-testing:EngineLabUITests/TouchTest/testPickV3]`. Simulator: "iPhone 17 Pro EngineLab" (YOUR-SIMULATOR-ID, iOS 27); the iPhone 16 Simulators are iOS 26.5 and cannot run the iOS 27 apps (V25).

## Seeing a cue (frame grabs, not recordings)
To prove a cue shows on screen (rim, stretch, poke), do not trust `simctl recordVideo`: it drops frames during the pull. Use a temporary UI test that press-drags about 100 pt and holds 3 s while a shell loop takes `xcrun simctl io <id> screenshot` every 0.4 s; log debug values with NSLog (not print) and read them with `xcrun simctl spawn <id> log show --last 5m --predicate 'eventMessage CONTAINS "TAG"'`. Remove the debug lines and the temporary test before committing. Full recipe: `references/pick-v3-details.md`.

## Blind feel critic (recordings, for scoring the feel)
1. Record, sound off: `xcrun simctl io <sim> recordVideo --codec=h264 --force <media>/run.mp4 &`, run `-only-testing:EngineLabUITests/TouchTest/testRecordPicks` (launches with `-clean`), then `kill -INT` the recorder. Media stays out of git.
2. recordVideo is variable frame rate (~44 fps avg): cut each pick by the log's ms stamp against the video's birth time (`stat -f %B`), touch to landing plus 0.5 s each side; frames at 10 fps: `ffmpeg -ss <s> -t <d> -i run.mp4 -vf fps=10,scale=360:-1,tile=6x5 sheet.jpg`. Copy the logs beside the sheets as A and B (no style names in file names).
3. A separate agent sees only the sheets and logs (no code, no reasoning, no names). Ask: anticipation (does the build-up make you want the pop?) and payoff (does the pop and flight reward it?) out of 10 per clip, ranked fixes one line each. At most 2 fix rounds, re-recording after each. Judge a cue by the sheet, not the log.
4. Luke's own score on the phone is the target; log his words below.

## New find (summary; full checklist `references/new-find.md`)
species model (fungi-species-profile -> fungi-mushroom-builder) -> placed and baked (blender-to-phone; in FungiV5 the Oregon stand generator places finds only where a source says, V41, and the red belt on logs, V43; forest-dressing visibility) -> break line split (break-line) -> scene.v2 find entry + check_scene.py -> Pick v3 hookup (ForestWorld: pivot = `break`, out = break normal) -> close pose + clipping survey (realitykit-world) -> rim and visibility on screen -> tests (check_pick.py per find, a touch test, the clip test's find count).
Bracket on wood vs ground mushroom: the bracket's `out` is the break normal out of the log, the close pose is turned round from straight out, its stub shows only after the pick; a ground find's `out` is up the stem, the close pose comes from its best viewpoint 40 deg up, its stub (stem base + litter) is always shown. Same curve, same cues.

## Scores so far
Blind feel critic (anticipation / payoff, Pick v3 vs Pick v2 in 3D): r2 5/4 vs 6.5/5; r3 4/4 vs 6/6; r4 4/5 vs 7/6; r4 fresh 5/6 vs 7/5. v3's payoff won, its build-up lost ("dead time" in the hush). Unbuilt ideas if Luke ever reopens it: lift/tilt the cap's front lip with tension, a sharper single punch at the pop. Luke on the phone, 6 Nov: W13 + rim "the bracket fungi great ... the chanterelle is also perfect"; 28fc7244 "Great. Pick v3, perfect." (V26). check_pick PASS (0.97 s, rim r 0.99) on every find since W13.

## Lessons (newest last; W8-W13 folded into the recipe above on 6 Nov)
- 2026-11-06 (verify): recordVideo dropped the pull frames (they came out identical); screenshot loop + held UI drag + NSLog showed the rim and wobble. Rule: frame grabs for "does it show", recordings only for the critic's motion read.
- 2026-11-06 (poke): pokeKick 1.2 was too small to see; the unit test `aTapPokesButNeverPicks` (wobble over 0.02, settles under 0.005) caught it; 4.0 shipped. Rule: every visible cue has a unit test with a size floor.
- 2026-11-06 (W14, kit move): Pick v3 moved to `Kit/Sources/Pick/` by `git mv` only (sha256 unchanged). Its Pick v2-in-3D needs (`Pick3DFeel`, `PickMath`, `CameraNudge`, `Pick3D.emitter/vignetteCard`) went to `PickPop.swift` unchanged; FungiV5 declares an empty `enum Pick3D {}` for the statics. Rule: never edit PickV3.swift to cut a dependency; move what it calls and prove it with the sha256 + PickV3Tests + check_pick.py.
- 2026-11-06 (W23): rules hook onto Pick v3 from outside: `ForestPlay.onPick(k)` is called from PickV3's existing `onPicked` at landing, so the rules see a pick only once it is in the basket; hashes unchanged, check_pick PASS on all 4 FungiV5 logs.
- 2026-11-06 (W38): a rules-only change (rot, species placement) still reruns the FungiV5 touch tests and check_pick: the pick logs come from the newest ForestTouchTest run, `$(xcrun simctl get_app_container <sim> com.thundergrouse.fungi.v5 data)/Documents/pick-logs`; PASS and the three lock hashes unchanged. A placement change moved the red belt into every stand, which the `-allFinds` touch tests never notice: only LoopTouchTest counts what is up without it.
- 2026-11-06 (W41): FungiV5's bundle id is now com.thundergrouse.fungifriends, so pick logs live in a new app container (`get_app_container <sim> com.thundergrouse.fungifriends data`); the old container still holds stale fungi.v5 logs, so check_pick on it would pass on old picks. Always fetch by the current bundle id.
- 2026-11-06 (W23 step 2): D1S1 has no red belt find (V41 old growth: chanterelles + blue knight), so the red-belt Pick v3 touch test moved to the Alder creek stand-in D3S1 (`-stand D3S1 -allFinds`) and D1S1 got its own test picking all 3 finds (`testD1S1Finds`). Pick v3 files untouched.
- 2026-11-06 (W43): D1S2 (4 finds) and D1S3 (2 finds) each pick with Pick v3 from `-find k -stand <id> -allFinds` (TwoMapsTouchTest.testD1S2AndD1S3Finds), the honey fungus on its stump or log top too; no Pick file touched, lock hashes unchanged.
- 2026-11-07 (W52, V74): the pinch out that glides back from a find is gated on `ForestPlay.pulling` (and on no glide), so it can never cut into a one-finger pull; no Pick v3 file, number or lock hash touched. Any new forest gesture must take the same `pulling` gate rather than a change inside PickV3.
- 2026-11-07 (W54, V75): the yard's "pinch out goes back up" reuses W52's rule as is: `HomePlay.pinch(_:)` keeps its own start fov and once-per-pinch flag but asks `Rig.pinchGoesBack(atFind: station != nil, ...)`, with `pulling: false` (nothing is picked in the yard). Any new place with close views (lab, yard, outbuilding) should call that one rule rather than a new threshold, so the gesture feels the same everywhere.
- 2026-12-08 (W193): `pick_chime_1`..`4` are NOT one note going up: each is a run of 1 to 4 notes, all starting on 1318 Hz (measured offline). Stepping the file number makes the cue longer, not simply higher. Rule: for "one step up" keep the file and raise AVAudioUnitVarispeed's rate (two semitones = 2^(2/12)); look at a sound file's notes offline before choosing it. Cues outside the pick live in `FungiV5/Sources/ForaySounds.swift`, one list, and set no audio-session category the pick or the ambience has set.
- 2026-12-08 (W188): the glide to a mushroom is `ForestPlay.glideSeconds` (2.2 s; a Foray sets 1.1 [p] in `ForayHost.walkIn`, 0 = a cut with Reduce Motion, and 2.2 again in `handBack`), and `onGlideEnd` tells when it ends (not after a cut). Rule: change a glide's length there, never in `Rig` (the yard and lab share its default) or a Pick file; Explore is unchanged because the run sets it back.
