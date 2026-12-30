# Pick v3 details (pick-feel reference)

Version 0.3, 6 Nov 2026 (W27: paths moved to the kit). Read with SKILL.md. Every number is in `PickV3Feel` / `Pick3DFeel` (`Kit/Sources/Pick/`, ls/v5-demo); locked by V26.

## Entity chain (PickV3.init)
pivot (at the break centre, world-aligned) -> lean (slide toward the finger, tremble, flight) -> aim (turns x to the pull direction) -> stretch (jelly: long along x, thin across) -> unaim -> undo (back by the pivot) -> the find. So the stretch acts along the pull about the break line. Crumbs at pivot + out x 1 cm, spore puff at out x 5 cm + 2 cm up.
The pull direction: the drag in screen points (x right, y up) mapped onto the camera's right and up vectors (drags under 4 pt keep the last direction).
Bend axis = out x pull direction; tremble = roll about `out`.

## Phases (logged as `phase`)
idle -> pull (finger or script) -> committed (pulled 120 pt then lifted) -> pop -> idle; letgo while tension falls after an early lift. `isBusy` blocks taps and pokes while anything is moving.

## Pop timeline (age a from the pop)
| a | What |
|---|---|
| 0 | stub enabled, tension reset, jelly = -0.14 (recoil), 16 crumbs + 6 puffs, haptic snap, pop sound (Pick v2 level 3, pitch 1), hush off |
| 0-0.05 s | hit-stop: the find holds, leaned out 1.2 cm |
| 0-0.3 s | every cue x u^2, u = 1 - a/0.3 (rim and edges included) |
| 0-0.12 s | push-in kick +0.04 falling to 0; 0.12-0.45 s a -0.02 sine dip (pull-out) |
| 0.05-0.25 s | camera shake (Pick v2 level 3: 4.5 pt, 45/38 Hz, fading) |
| 0.05-0.33 s | launch up 0.6 x 140 pt x 1.5 mm/pt = 12.6 cm, ease-out, half turn (roll pi) |
| 0.33-0.45 s | hang 0.12 s (level 3), a 4 mm bob; flight target fixed: camera + q x (0.06, 0.09, -0.35) m (top right, below the status bar) |
| 0.45-0.85 s | flight 0.4 s: across eased in, the rest eased out, another half turn, scale to 0.35 |
| end | land: find disabled, rim 0, chain reset, land sound, haptic tap (0.3, 0.6), log "land" + finish, onPicked |
Reduce Motion: no shake, no push-in, half jelly; the pop is a 0.4 s rise of 30 pt with a fade.

## Every haptic (PickHaptics; off with the debug "haptics" switch; nil in the Simulator and under tests)
| When | Pattern (intensity, sharpness) |
|---|---|
| touch down (grab) | tap (0.3, 0.5) |
| pull | continuous loop, 0.08 + 0.52 T^2, 0.2 + 0.4 T, resent when either moves 0.02 |
| early lift (let go) | stop, tap (0.25, 0.2) |
| pop | stop, snap: (1.0, 1.0) at 0 + (0.45, 0.35) at 0.05 s |
| land | tap (0.3, 0.6) |
| wrong tap | tap (0.2, 0.8) |
| poke (close tap on the find) | tap (0.3, 0.6) |

## Launch flags (EngineLabApp `LabMode`)
`-silent` no sound (also automatic under XCTest) | `-pickLog` tension logs | `-pickV3` start on Pick v3 (set in init: `didSet` does not run there, so the code calls `usePick` itself) | `-clean` hide the UI for recordings (the numbers line moves to the world view's accessibilityValue) | `-atFind` start at the red belt's close pose | `-find <k>` start at find k (0 red belt, 1-3 chanterelles) | `-view <v>` start at viewpoint v | `-modeA` splat forest.
Numbers line (accessibility id `stats`, or `world` value with `-clean`): view, heading, pitch, fov, "pick v3", close/far, finds n (far taps that glided), nudges n, logs n, `find x,y` (the find on screen, 0..1, so a test can tap it), "picked".

## Frame-grab verification (does a cue show on screen?)
1. Add NSLog lines with a tag (e.g. `NSLog("RIMDBG %.3f", r)`) where the value is set. print() does not reach the unified log.
2. Add a temporary UI test: launch `-silent -pickV3 -find <k>` (or `-atFind`), wait for `stats`, then
   `mid.press(forDuration: 0.1, thenDragTo: mid.withOffset(CGVector(dx: 0, dy: -100)), withVelocity: 100, thenHoldForDuration: 3.0)`
   (about 100 pt, under the 120 pt pop distance, so the curve sits near the top without popping; for the pop itself drag past 120 pt).
3. While it runs: `for i in $(seq 1 30); do xcrun simctl io <id> screenshot "$OUT/f_$i.png"; sleep 0.4; done` (in the background, started just before the drag).
4. Read the values: `xcrun simctl spawn <id> log show --last 5m --predicate 'eventMessage CONTAINS "RIMDBG"'`.
5. Compare the frames (crop the find; a montage or a pixel diff). Poke: tap instead of drag and grab every 0.1 s for 0.5 s.
6. Remove the NSLog lines and the temporary test before committing; re-run the real tests.
Why not recordVideo: it is variable frame rate and dropped frames during the pull (the pull frames came out identical, 6 Nov).

## Signed phone build (MacBook)
`xcodebuild build -project MushroomGame.xcodeproj -scheme EngineLab -destination 'id=YOUR-IPHONE-ID' -derivedDataPath build DEVELOPMENT_TEAM=YOUR-TEAM-ID CODE_SIGN_STYLE=Automatic -allowProvisioningUpdates`, then `xcrun devicectl device install app --device <id> build/Build/Products/Debug-iphoneos/EngineLab.app`. Never launch it on Luke's phone. Probe signing first (phone-perf, Signing).
