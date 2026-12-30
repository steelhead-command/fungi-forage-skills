---
name: phone-perf
description: "Measure FungiV5 (and EngineLab) on Luke's iPhone 17 Pro and write the fixed phone-numbers report per place (forest stand, table map, lab, grow room): frame rate while gliding, worst frames and hitches from Instruments (xctrace), load time, memory, GPU textures, app size and triangles, plus a 30 fps screen recording; the unattended signing probe; reading a phone bug from Luke's own screen recording. Use when anyone says measure on the phone, phone numbers, fps, hitches, stutter, memory, app size, Instruments, xctrace, signing hangs, or a bug only the phone shows. Not for Simulator-only numbers as a verdict (realitykit-world) or the old app's budgets (fungi-bug-hunt)."
---

# phone-perf

Version 0.3, 6 Nov 2026 (MacBook, W27 skill review). 0.1 W3 (EngineLab A/B); 0.2 signing probe; 0.3 moves the recipe to FungiV5 places (V28, V44), drops the splat-forest mode (V14), folds the W13-W32 lessons.
Files beside this one: `measure.zsh` (one Instruments recording + text summary). The MacBook's plain steps: `design/engine-judge/PHONE-STEPS.md`.

## Rules
- V1: "You on the phone + numbers": numbers sit beside Luke's play, never replace it. V14: the forest is baked, the mushroom splat later; there is no splat-forest mode to measure any more.
- V44: every place is baked and drawn with the one unlit material, so every place reports the same fields.
- Never install on Luke's phone without him saying it is free; never launch it there yourself. Phone on silent; tests sound off.
- One heavy job at a time: `FGC_WAIT=120 zsh <newest branch>/.claude/skills/fungi-game-check/scripts/lock.zsh run <job> <cmd>`. `measure.zsh` takes it for the recording; take it yourself for the build.
- A number not measured on the phone is written "not measured", never guessed, never copied from the Simulator (GPU texture memory is invisible there).
- Never screen-record during the Instruments pass. Separate passes; `Game Memory` (allocations) in its own pass too.

## Signing (unattended builds)
- Key "Apple Development: YOUR NAME (YOUR-CERT-ID)", team YOUR-TEAM-ID (passed on the command line, never written into project.yml). The first use asks a keychain window only Luke can answer (Always Allow).
- Probe first, every unattended device build (20 s, killed if it hangs):
  ```
  cp /usr/bin/true "$TMPDIR/probe_bin"
  perl -e 'alarm 20; exec @ARGV' codesign -f -s "Apple Development: YOUR NAME (YOUR-CERT-ID)" "$TMPDIR/probe_bin"; echo "exit $?"   # 0 OK; 142 hung
  ```
  142 from an agent shell: retry once from an unsandboxed shell (a sandboxed shell may not reach the keychain). Still blocked: build unsigned (`CODE_SIGNING_ALLOWED=NO`) as compile proof, write the one command for Luke, stop. Never leave a build waiting on the window (W13 lost 13 min).
- Device build: `xcodebuild build -project MushroomGame.xcodeproj -scheme FungiV5 -configuration Release -destination 'id=YOUR-IPHONE-ID' -derivedDataPath build DEVELOPMENT_TEAM=YOUR-TEAM-ID CODE_SIGN_STYLE=Automatic -allowProvisioningUpdates`; install only when Luke says free: `xcrun devicectl device install app --device YOUR-IPHONE-ID build/Build/Products/Release-iphoneos/FungiV5.app`.

## Recipe (MacBook, phone attached, Xcode 27.x)
1. Device id: `xcrun devicectl list devices`. Build Release (numbers match a shipped app), install as above.
2. **Route per place**, by hand (Luke or with his OK), 3 times: forest stand = the 3 viewpoints, glide to each find, one pick, Put back; table map = whole view, open each drop-in, pinch; lab/grow = glide to every station. Debug numbers on screen with `-debug`: the accessibility value of `world` / `map` / `lab` (`load`, `look`, `first frame`, `mem a -> b`, `views n`, fps, tris). A scripted device route needs a signed test runner: later card.
3. **Instruments**: `APP=FungiV5 zsh .claude/skills/phone-perf/measure.zsh <label> <device id> <out> [seconds]` (launches the app on the phone: only with Luke's OK; without APP it measures EngineLab mode A/B) records `Animation Hitches` + `RealityKit Frames` + `RealityKit Metrics` (`xctrace record --device <id> --attach <App> --time-limit 90s --no-prompt`), exports `hitches`, `displayed-surfaces-per-second`, `displayed-surfaces-interval`, writes `<out>/<label>_summary.txt`; `--parse <trace> <out>` re-summarises. Templates on Xcode 27.1: Animation Hitches, RealityKit Trace, Game Performance (+ Overview), Game Memory, Allocations, Metal System Trace, App Launch (no "Core Animation FPS"). Run `xctrace list templates` and `export --toc` before trusting a name; use `--device`, not `--device-name`; the export shares values by id/ref (resolve them); the parser takes the busiest display. GPU texture memory: `Game Memory` or `Metal System Trace`, separate pass.
4. **Recording**, separate pass: `xcrun devicectl device capture screen-record --device <id> --destination <label>.mp4 --duration 75`, then `ffmpeg -i <label>.mp4 -r 30 -c:v libx264 -crf 18 <label>_30fps.mp4`.
5. **App size**: `du -sk` of the .app (built) and iPhone Storage "App Size" (installed, the one in the table). No art compression ever: size is reported, not cut.

## Fixed report (`phone_report.md`; every cell filled or "not measured")
```
# Phone numbers - <App>
Device: iPhone 17 Pro | iOS: <Settings> | Build: <branch@short hash> | Date: <YYYY-MM-DD> | Configuration: Release

| Place | Median fps gliding | Worst 1% frame ms | Hitches (count / total ms) | Load s cold / warm | Memory MB peak | GPU textures MB | Triangles |
|---|---|---|---|---|---|---|---|
| <stand id / table map / grad lab ...> | | | | | | | |
App size MB (installed): <n>. Sources: fps/hitches = <label>_summary.txt (90 s, route x3); load/memory/tris = numbers line; GPU = Game Memory pass; size = iPhone Storage.
Recordings: <label>_30fps.mp4 (sha256 in SHA256SUMS).
## Could not measure
- <each "not measured" and why>
```

## Simulator reference (not phone numbers; for planning only)
| Place | Art | Load + look | Memory (phys) | fps |
|---|---|---|---|---|
| Alder creek forest (W13) | 126 MB patch, 1.07 M tris, ~553 MB GPU | 5.1-5.6 s | 129-143 MB | 60 |
| Oregon table map (W22) | 78.6 MB, 512 k tris, 228 MB GPU | 0.65-0.72 + 0.07-0.63 s | 36 -> 84 MB | 56-60 |
| Graduate lab (W26) | 33.8 MB, 231 k tris, ~303 MB GPU | 0.86-0.98 + 0.09-0.10 s | 88 -> 120 MB, 147 after all stations | 59-61 |
Phone: none of these places measured yet. Re-measure GPU memory on the phone before adding a second room.

## Phone-only bugs
- The phone's crash logs need the phone awake: `devicectl device info files --domain-type systemCrashLogs` gave CoreDeviceError 4016 while it was locked.
- Luke's own screen recording is evidence: make a frame sheet at 3 fps (`ffmpeg -vf fps=3,scale=360:-1,tile=6x5`) around each screen switch before forming a theory; the order of switches matters (W32: map drawn after the first return from a forest, black after the second; no Simulator reproduced it).

## Check
- Every row filled; every blank "not measured" with a reason. Each fps/hitch number traces to a summary and its .trace. Nothing from the Simulator in the phone table.

## Lessons (newest last; W3-W32 folded above on 6 Nov, W27)
- 2026-11-06 (W27 review): no place in FungiV5 has phone numbers yet; the first phone pass should cover a forest stand, the table map and the lab in one install.
- 2026-11-06 (W23 step 2, Simulator only, phone not measured): D1S1 (1.57 M triangles, 452 MB GPU textures per the mini) loads in 2.8-4.0 s + 0.13 s look; app memory 78 -> 225-233 MB; 60 fps at the find close views. Hold one forest at a time: two would roughly double texture memory on the phone.
- 2026-11-06 (W43, Simulator only, phone not measured): Oregon table v2 (519 k triangles, 239 MB GPU textures per the mini) loads in 0.7-1.5 s + 0.07-0.10 s look; Nordmarka's table (521 k, 244 MB) in 0.8-1.0 s + 0.08-0.10 s; one table held at a time, so a map switch costs one load and memory stays flat (~130 MB). D1S2 (1.45 M triangles, 453 MB) loads in 3.0 s + 0.14 s look, D1S3 (1.31 M, 448 MB) in 2.7 s + 0.16 s; each adds ~115-130 MB in the Simulator. First phone pass still owed: both tables and one W19 stand.
- 2026-11-27 (W101, Luke's phone notes Thu 26 Nov): every forest walk-in reached 2.6-3.3 GB with 82-809 MB free and iOS restarted the game seconds later; W92's 1,500 MB walk-in guard let go only the home while the quiet lab (~1.7 GB) stayed. Rule: a forest is never shown under ForestRoom.floorMB [p 700 MB]; lab, grow rooms, yard, cottage go in that order. Copying the phone's records is now its own recipe: `../phone-records/SKILL.md`.
- 2026-11-27 (W101): a "memory warning" note that says "nothing let go" while things are held means the hook runs before the let-go or misses a holder; the note must be written after and name each thing.
- 2026-11-28 (W104, Simulator only, phone not measured): D1S1 off vs on (green 10 Nov folder, full-colour floor light), separate fresh launches, game's own speed notes: off 233.4 MB / load 8.3 s, on 231.1 MB / load 5.3 s (map walk-in touch tests: off 269.3 MB, on 243.2 MB). The green set costs no extra memory; the speed note's art list now names the folder loaded ("floor_try/oregon_D1S1/...").
- 2026-11-28 (W108, Simulator only, phone not measured): full-colour floor light on all stands, one stand per kind, off vs on, separate fresh launches, game's own speed notes: D1S1 230.5 -> 246.3 MB (+15.8), D1S2 +1.6, D1S3 -3.8, D2S1 +13.7, D2S2 -0.2; all far under the 150 MB [p] line. The Simulator gives no free-memory figure, so W101's 700 MB walk-in floor is only checked on the phone.
- 2026-11-28 (W106, Simulator only, phone not measured): `cardLight` decodes `cards_lm.png` (4096 x 4096) as full-colour RGBA (about 64 MB before mips vs about 16 MB as r8), yet D1S1 Fern floor off vs on, separate fresh map walk-in launches (W106FernFloorMemoryTest), game's own speed notes: off (10 Nov files) 257.4 MB / load 4.95 s, on (W109d set, floor and card light in colour) 244.7 MB / load 4.80 s. A single launch per side varies by more than the light map's size; read the phone after his round.
- 2026-11-28 (W109g, Simulator only, phone not measured): the 20 W109g floor sets, Fern floor off vs on, separate fresh map walk-in launches (W109gFernFloorsMemoryTest, 743 s for 40 launches), game's own speed notes: new growth and plantation +11 to +19 MB (D9S3 229.8 -> 248.6), old growth and alder creek within 1 MB except D2S1 (274.2 -> 246.7), burn +2 to +5 MB (all near 180 MB). Highest on: D6S3 267.5 MB. The sets' own textures 494-573 MB GPU, all under 600 MB. Debug Simulator app 5.95 -> 8.84 GB (fern_try 3.05 GB); Beta and Release leave fern_try out, unchanged.
- 2026-11-28 (W109g): the V5Rules package run had 1 issue on its first pass while the 40-launch Simulator memory test was running, then passed twice (465 tests). Rule: run `swift test` before or after a Simulator UI run, not during it, and rerun once before calling a rules failure real.
- 2026-11-28 (W115, Simulator; phone to read after the next install): a let-go read is not a freed read. The yard read whose result is dropped (W101's gen bump) ran 16-18 s and took the footprint to +930 MB before it ended; on the phone (28-47 s, 1.6-1.9 GB) that is what killed two forest walk-ins within 30 s of opening. Rule: when a place is let go, ask "is its read still running?", not just "is it held?"; the walk-in now waits for such a read and writes "waited N s for the yard read" in the notes.
- 2026-11-28 (W115): a memory probe must keep sampling after the thing it watches says it ended. The test writer's probe stopped when the Swift Task ended (1.0 s after a cancel) and read "+0 MB after cancel"; sampling 20 s past the cancel showed +890 MB. Rule: sample a fixed window (20 s+) after a cancel or let-go, never "until the Task ends".
- 2026-11-28 (W114a, Simulator; phone to read after the next install): "One place at a time" (V185) trades load waits back for memory. Kept Simulator, tap to the game's own held-set settled: cottage -> yard 21.3 s and lab -> yard 19.4 s with the real yard (-yardArt; the phone was 28-47 s), yard -> lab 4.0 s, yard -> grow room 1.6 s, map -> forest 7.5 s, forest -> cottage table 7.0 s. Rule: the phone's notes now carry a "move" line per door (from, what was let go, footprint before -> after); read those after the install, never quote Simulator waits as phone waits.
- 2026-11-28 (W114a): a notes line meant to be read back as the LAST line by a touch test lands under the place's own load line, which comes after PerfNotes' 3 s frame-rate sample (the yard's line overwrote the move line 1 s after it). Rule: write such a line OnePlace.noteDelay (4.5 s [p]) after the place's art is in, or the test reads the load line.
- 2026-11-29 (W114c, Simulator; phone to read after the next install): the yard's one file 18.5 s median read, its pieces structure 7.9 s + trees 1.6 s (52 %), blades 9.5 s alone (5 M triangles, 2 pictures: triangle count, not pictures, sets a mesh-heavy piece's read time). In the game: near-first yard ready 12.5 s (row on) vs 24.2 s (row off), app start to the yard shown 16.2 s vs 27.9 s; footprint 636 MB when shown on, 1,201 MB after the blades, 1,193 MB off (the ground light map is held twice, about +8 to 17 MB).
- 2026-11-29 (W114c): a "slowest frame in the 3 s after shown" rule cannot tell a behind-read's cost from the place's own first-drawn hitch: on the Simulator the one-file yard's sample had a 7.4 fps slowest frame with nothing read behind, the pieces yard 8.7 fps while the blades were read; the averages (48.5 vs 56.7, and 60.0 after the last piece) are what separate them. Compare against the row-off line before acting on a slowest-frame rule.
- 2026-11-29 (W117): the notes had no line at a clean leave, so a kill could only be guessed from a missing line. Now the game writes a "leave" line when it goes to the background (one, never two in a row) and an "ended without leave" line at the next start if the last run lacks it. Late writers (PerfRecorder.finish after its 3 s sample, the first-frame lines, both move lines) take `RunEnd.leaves` when they begin and drop the line if a leave came since, so a late load line never makes a clean leave read as a kill. Rule: any new delayed notes writer captures `RunEnd.leaves` when it begins and checks `RunEnd.writes(begunAt:)` just before it writes. Phone check after the next install: a start after a kill has the "ended without" line and a clean close does not. [30 Nov skills review: the fix-round line below says this "no leave line" check is false on the first start after an update and replaces it with begin lines; both kept, read them together.]
- 2026-11-29 (W117 fix round): a "the last run was killed" check that reads "no leave line" is false on the first start after an update, because notes from the older build never had leave lines. Rule: a run-end check needs a marker the new build writes itself: each start writes a "begin" line first (FungiV5App.init, before any other line), a "back" line on return after a leave, and "ended without leave" is written only when the LAST begin line's last leave-or-back line is not a leave; notes with no begin line write nothing. Readers of these lines look for their own place word, never "the last line". Test the check on a file of its own with `RunEnd.Run(writer:)`, never through the app's shared counter (a test's leave would drop the app's late lines).
- 2026-11-30 (W128): work that a frame loop repeats with the same answer (the partner ranking while a pick is open: 120 times in 120 frames) is kept with a key of what it depends on (dish 1 and a kept copy of `store.game`; a copy-on-write value is free to keep and an unchanged one compares fast) and worked out again only when the key moves. Never add a didSet to `GameStore.game` for this: it turns every in-place change to the game into copy-and-set, and the W117 grow room door test went red 2 of 4 (base 4 of 4). Put a counter on the work first so a unit test can prove once-not-per-frame (red 120, green 1). Anything that also changes with the clock alone (a dish turning cut-ready) needs its own key or is listed as an open question.
