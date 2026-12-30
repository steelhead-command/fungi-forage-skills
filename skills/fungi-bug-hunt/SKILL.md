---
name: fungi-bug-hunt
description: "Hunts for bugs in the Fungi Forage mushroom game (iOS, this repo) and writes a plain bug list for Luke in handoff/BUGS.md. It FINDS bugs and never fixes them. Runs the game's tests, seeded random-play sweeps, scripted touch tests on the Simulator (taps, drags, scrolls, rapid taps, leaving and reopening), screenshot comparisons on every tab, a crash and console scan, and frame rate and memory against budgets. Use it whenever someone asks to hunt, find, sweep or look for bugs in the game, test today's beta, check what's broken, check whether something 'sticks', 'does nothing', 'crashes' or 'looks off', or to fill or refresh BUGS.md, even if they don't say 'bug hunt'. Not for fixing a bug (that is fungi-bug-fix) or for a plain build-and-install (fungi-game-check)."
model: opus
effort: medium
---

# fungi-bug-hunt

Version 1.2, Sun 15 Nov 2026 (W237: adds the V5 hunt section). **Scope: the sections down to "Writing BUGS.md" are the old 2D app only** (`-testMode`, tabs, GameCore sweeps). FungiV5 has no `-testMode` or tabs: for it, skip to **"V5 hunt (RealityKit game)"** below, the recipe as first run for real on 15 Nov 2026.

Find bugs, prove them, list them for Luke. **Never fix anything**: no edits to the repo, no commits, no branch changes. The
only files you write are `../handoff/BUGS.md` and the hunt folder `../night-run/hunt/<date>/` (baselines in
`../night-run/hunt/baselines/`). Paths here are relative to the repo root `app/`; quote them (the game folder has a space).

Scripts are in `.claude/skills/fungi-bug-hunt/scripts/` (call it `$S`). Each prints short verdict lines and keeps the
full log on disk. **Read the verdict lines, not the logs**; open a log only to quote the line that proves a bug.

## House rules (they protect Luke and the other agents)
- **Silent:** every launch passes `-testMode -soundOff` (the scripts do). Never play audio: Luke is often at this Mac.
- **One heavy job at a time:** the scripts share fungi-game-check's lock (`night-run/.heavy-job.lock`); a busy lock waits
  15 min, then the step prints `BUSY` and you record it as not checked. Never start a build or Simulator session beside one.
- **Locked files** (PickFeel, PickFX, ForestScene, the pick sounds, the Looks tier lines) are only ever read.
- **Flaky rule:** a failure seen once is re-run 3 more times. Passes on a rerun = "flaky" (still listed, lower down).
  `rerun.sh` does this for checks; for a touch probe, re-run it with `TOUCH_ONLY=<probe> zsh $S/touch.sh` 3 times.
- No known-flaky check is written down in the code or notes (searched 29 Oct 2026). If one shows up, note it in BUGS.md.

## Steps
Run `export HUNT_RUN="$(zsh $S/start.sh | sed -n 's/^hunt folder: //p')"` first (marks the start time, reports the
Simulator, the installed game, the touch tool, the baselines and the lock). Then:

1. **Baseline.** Use the **fungi-game-check** skill and run its quick check. If that skill is missing, run
   `zsh $S/baseline.sh` (GameCore tests + `App/Checks/run.sh`, each under the flaky rule, ~4 min). A failing check is a bug.
2. **Seeded random play.** `zsh $S/monkey-sweep.sh 5` (5 seeds × 20 flows × 200 steps, ~75 s per seed). Seeds are set
   by `MONKEY_SEED` and `MONKEY_FLOWS`; no file is edited. A broken rule prints `run k: <rule>`; the replay recipe is
   `MONKEY_SEED=<seed> zsh App/Checks/run.sh monkey`. The monkey plays the forest and calls the Lab, Breed and Barcode
   rules directly; it never touches their screens, so step 3 covers those.
   Before listing a monkey find as a game bug, check whether the failing step went through a checks-only shortcut
   (e.g. `lookCloserSeeingAll` in `App/Sources/ForestFlow.swift`): on 29 Oct seed 1001 was the checker's own shortcut,
   not the game. If so, title it "the random-play checker trips over its own shortcut" and say a player can't reach it.
3. **Touch tests on the Simulator.** Needs the game installed (fungi-game-check builds it). `zsh $S/touch.sh all`
   runs four probes with the `axe` command line:
   - `barcode`: on the Barcode bench (`-shot lab-idle`) taps Barcode, Barcode + fingerprint, Barcode all, ‹ ›, and the
     Shelf and Breed bench buttons; each must change the game (`test-state.json`) or the screen. Catches **dead buttons**.
   - `shelf`: on the Breed bench (`-shot lab-breed-one`) swipes the shelf sideways, long-presses a strain and drags it
     onto the tray, drops a drag off the tray then checks the shelf still scrolls and taps, and taps one strain 10× fast.
     Catches the **stuck shelf drag**.
   - `tabs`: 15 fast tab switches. `background`: leave for Settings and come back on three screens; dark mode switch.
   If `touch.sh` exits 4 (no `axe`), read `.claude/skills/fungi-game-check/TOOLS.md` and do the same probes by hand
   with the tool it names (MobileBuildMCP: launch with the same flags, read the screen's element list, tap by the
   ids `lab.strain.<n>.barcode`, `lab.strain.<n>.both`, `lab.barcode.all|previous|following`, `lab.bench.<station>`,
   `lab.breed.shelf.<n>`, `lab.breed.tray`, `tab.<name>`; screenshot before and after each). With no touch tool at all,
   mark step 3 "not checked" and say which two of Luke's reports it could not confirm.
   **No axe and no MobileBuildMCP (the case on 29 Oct 2026):** use the XCUITest runner in `$S/xcuitest/` (a tiny separate
   project outside the game; it drives the installed game by bundle id with real holds and drags). Copy it to a scratch
   folder, `xcodegen generate` there, then under the lock:
   `FGC_WAIT=10 zsh .claude/skills/fungi-game-check/scripts/lock.zsh run hunt-touch zsh -c "cd <scratch> && TEST_RUNNER_HUNT_OUT=<run>/touch xcodebuild test -project HuntTouch.xcodeproj -scheme HuntTouch -destination 'id=<UDID>' -derivedDataPath <scratch>/dd -only-testing:HuntUITests/HuntTouchTests/<test>"`
   with `<test>` = testBarcodeShot, testShelfMatch, testStuckAfterDrop, testTabsAndBackground; grep the `HUNT|` lines.
   Limits: drag only a strain of the species already on the tray (another species is refused by design); no test screen
   has more strains than fit on screen, so "the shelf will not scroll" cannot be reached; the tab bar's ids are not seen. A drag the tool can't perform
   is COULD NOT CHECK, never a bug.
4. **Screenshots vs baselines.** `zsh $S/shots.sh` takes 11 screens (home, forest, garden, guide, market, three Lab
   benches, map at night and in rain, the forest floor) and diffs each against its baseline (more than 2% [p] of pixels
   moved = CHANGED). The first run stores the baselines and says so: report "baselines created, nothing compared".
   A CHANGED screen is only a lead: open the baseline, the new shot and the `-diff.png` (red = changed) and list it
   only if something is actually wrong (cut off, overlapping, missing, unreadable, wrong colour). Planned art changes
   are not bugs. Replace baselines (`--rebase`) only when Luke has approved the new look.
5. **Crashes and console.** `zsh $S/logscan.sh`: the game's errors and faults since the start (Apple's known system
   chatter set aside) and any new crash report, with its exception and top frames. A crash is always severity "crash".
6. **Frame rate and memory.** `zsh $S/perf.sh` (~1.5 min): memory on four heavy screens against 800 MB [p], the
   forest's own fps log against 50 fps [p] and its GPU memory against 500 MB [p]. The Simulator draws with the Mac's
   GPU, so frame rate here is a smoke test; hangs over 250 ms [p] and real-phone numbers are not measured
   (fungi-perf-test does the phone). All budgets are placeholders until Luke sets them.

If a step cannot run (BUSY, Simulator not booted, game not installed, no touch tool), keep going with the next and list
it under "Not checked". Nothing waits on Luke.

## Writing BUGS.md
Keep the first line exactly: `# Bug list (written by fungi-bug-hunt; Luke picks what to fix)`. Under it, write
`Hunt <date>, build <branch @ commit> (from start.sh)` and replace the old list with this hunt's. Old entries that
fungi-bug-fix marked (`fixed on ls/fix-…` or `fix stopped: …`) and that this hunt did not see again move, one line
each, to a `## Marked by the fixer` section at the bottom; if the hunt sees one again, it is a new entry that says so.
One entry per bug, numbered, most severe first (crash, then blocks play, then wrong, then looks off; flaky after
steady within a level):

```
## 1. <plain-words title: what the player sees, e.g. "Barcode all does nothing">
- Where: <tab and screen, e.g. Lab > Barcode bench>
- How to see it: <numbered steps Luke can do on his phone, no test flags>
- How sure: seen <N> of <M> runs<; flaky>
- Severity: crash | blocks play | wrong | looks off
- Found on: <branch @ commit>
- Proof: <screenshot path(s), the log line, or the check/test name and its FAIL line; for a monkey find the replay
  `MONKEY_SEED=<seed> zsh App/Checks/run.sh monkey` and its `run k:` line; for a touch find the touch.sh line>
```

Plain words only: what the game does or shows, never function or file names in titles or steps (file paths belong only
in Proof). One bug per entry; merge duplicates seen by several steps and count them once. A "could not check" is not a
bug. Then end with:

```
## Not checked
- <each step or probe that did not run, and why>
- <what the Simulator cannot show: haptics, real touch feel, phone frame rate and memory, VoiceOver use>
```

Finally, reply with the bug count by severity, the two acceptance cases (stuck shelf drag, dead Barcode buttons):
confirmed / not seen / not checked, and what was not checked. No fixes, no "how to fix" advice.

## V5 hunt (RealityKit game)

Version 1.0, Sun 15 Nov 2026 (W237, mini, 08:05-08:56 at ls/v5-demo @ cc0c68f3; first real run, 51 min against a 3 h guess).
Paths are from the code folder (the build lane's worktree, e.g. `wt-v5-demo-skills`); the board is `../handoff/v5/board`,
the lock folder `../night-run`. The 2D steps above (start.sh, monkey sweep, axe, shots.sh) do not apply to FungiV5.

### Rules
- **Finds only.** No game file changes. Work on a hunt branch made at the tip of `origin/ls/v5-demo`; until the list is
  written the only new files are under `build/` (untracked). The skill section is the only commit, at the end.
- **Silent.** Every launch passes `-silent -soundOff`. Stills only, no screen recordings (V130). Never Luke's iPhone.
- **One Simulator, inside the Xcode lane lock.** Use the lane's kept Simulator (15 Nov: YOUR-SIMULATOR-ID "iPhone 17 Pro W200").
  Every xcodebuild runs as
  `FGC_LOCK=../night-run/.xcode-lane.lock FGC_WAIT=90 zsh .claude/skills/fungi-game-check/scripts/lock.zsh run w<card>-hunt <cmd>`.
  Blender stays on the main lock.
- **Pick v3 is read only.** Check the three hashes before and after (`shasum -a 256` of Kit/Sources/Pick/PickV3.swift,
  Kit/Sources/Pick/PickV3Support.swift, Kit/Resources/Materials/Baked.usda: ed71b67de329, 75064f3a7399, 90a8e79e62b5).
- **Every cause is marked** verified (file + function you read) or GUESS (with the step that would check it).
- **Fold, do not duplicate** (V111): each find goes to the LEDGER line, BUGS-LUKE file or card that already covers it;
  only a must-fix with no home gets a new card (W238a onward, one per must-fix, in rank order).
- **Test seeds are not player bugs.** `-labTest`, `-coldTest`, `-growTest` skip game time with a debug skip that is not
  saved, so seeded dishes and flushes go back after a relaunch. List these under "Not bugs", never ranked.

### Recipe as run
1. **Read first:** every `tasks/PLAY-*.md`, LEDGER.md sections 1 and 4, the latest `BUGS-LUKE-*.md` (Luke's own reports
   name the walks that matter, e.g. B12 "Only after I was in the yard did it come back black.").
2. **Suites: reuse the last gate's logs, do not re-run.** If the tip of ls/v5-demo is a merge whose gate ran all three
   suites green in one lock job (rules, app unit, touch), take its counts, its failures and its reruns from the card's
   RESULT and the gate logs (15 Nov: RESULT-W242a, rules 459, app 320 with 16 known issues, touch 87, no rerun, so no
   flaky test). This saved about 2 h (unit 3,317 s, UI 4,154 s). Re-run the suites only if the tip has no such gate.
3. **One build for the hunt:** `xcodebuild build-for-testing -project MushroomGame.xcodeproj -scheme FungiV5
   -destination id=<UDID> -derivedDataPath build` (inside the lock). This gives both the app and an `.xctestrun`.
4. **Existing touch tests by name**, no rebuild:
   `xcodebuild test-without-building -xctestrun build/Build/Products/FungiV5_iphonesimulator<ver>-arm64.xctestrun
   -destination id=<UDID> -only-testing:FungiV5UITests/<Class>/<test> -resultBundlePath build/w<card>/<name>.xcresult`
   (15 Nov: the pairing, cross dish, DNA and named-child tests, then a relaunch walk after each).
5. **Ad-hoc walk runner for everything else** (never committed): a tiny XcodeGen project in `build/w<card>-xcui/`
   (an empty host app + a UI-test bundle, `CODE_SIGNING_ALLOWED: NO`) whose tests drive the installed game by bundle id
   `com.thundergrouse.fungifriends`. Install the hunt build with `xcrun simctl install <UDID> build/Build/Products/Debug-iphonesimulator/FungiV5.app`,
   then run one walk at a time with `-only-testing:<Bundle>/<Class>/<walk>`, its log in `build/logs/w<card>-<walk>.log`.
   Helpers that paid off:
   - `launch(args, fresh:)`: always `-silent -soundOff`, `-freshSave` unless the walk is a relaunch (`fresh: false`).
   - read the screen's own numbers line (the `value` of the `home`, `map`, `world`, `lab`, `grow` elements; `-debug`
     adds fps, triangles, load time and `mem`) and print `W<card>|<walk>|<what>|<line>`; grep these lines, not the log.
   - `waitFor(element, "<text in the numbers line>")` instead of fixed sleeps where possible (`station map_table`,
     `baked x`, `W44 yard art`).
   - tap scene spots by the normalized points in the numbers line (`area outbuilding 0.948,0.572`).
   - **double tap at a fixed screen point** (tap, 0.15 s, tap the same coordinate), not the element twice: this is how a
     finger really lands when a button relabels or slides under it. It found the 15 Nov money bug.
   - stills via `XCUIScreen.main.screenshot()` to `build/w<card>-shots/<walk-prefix>_<step>.png`.
6. **Walk order** (15 Nov; one walk = one test, A to N):
   A travel round and the cottage map after the forest and after the yard (demo, `-debug`); A2 the same with the real
   yard (`-yardArt`); B taps during glides in every place; C relaunch mid-step (held mushroom, crate, decorations, forest,
   basket, stand); D the log bed by hand and relaunch (`-logBedTest`); E grow rooms old and new (`-growTest`,
   `-newGrowRooms`), cart push and relaunch; F, H lab relaunch (`-labTest`, `-coldTest`, `-labStation`); G travel between
   every pair of places; I memory with the real yard (cottage, yard, map, lab, forest, back); J real-yard stations
   (basket pop with `-allFinds -homeTest`, slip, log bed); K leave the app to the home screen and back in five places;
   L rapid taps on coin spends; M double tap on every button that spends coins; N the farm stand's locked crate.
   Coins for spend walks with `-coins 4000`. Walk at least one loop with `-yardArt`: the stand-in yard the touch tests use
   is 120 MB, the real one 1.18 GB, so no touch test sees real-yard memory.
7. **After the walks:** contact sheets of the stills (`build/w<card>/sheet.py`, 8 across, file name on each) for your own
   look; crop any suspect area; the console since the start (`log show --start <start>` filtered to FungiV5) into
   `build/w<card>/console-errors.log`; new crash reports in `~/Library/Logs/DiagnosticReports` (check mid-run and at
   the end); copy the game's perf notes (W208, `perf-notes.jsonl` in the app container) to `build/w<card>/`.
8. **Blind look:** one Opus-medium agent sees only the PNGs, writes its top 5 and a line per still, and checks byte-
   identical pairs with `cmp` (an identical before/after pair means the view never changed). Triage every one of its
   top 5 into the ranked list, "not bugs" or "leads" before the list is final.
9. **Rank:** crash, broken rule, blocked loop, a look Luke rejected, polish. Each find: steps (launch flags), what should
   happen (decision row or card, quoted), what happened (numbers), proof (still + log line), cause verified or GUESS,
   the name of the test that would be red, and where it folds. Write the list to `build/w<card>-hunt-draft.md`, then to
   the board as `tasks/HUNT-V5-<date>.md` with three plain lines for Luke at the top; mail it to the MacBook.
10. **Fold** each find into its ledger line or card (step 6 table in the list). File W238a onward for must-fixes only.
11. **Clean up** the walk runner's derived data, result bundles and the test-run file; log free disk.
12. **Skill update and skill-only merge:** edit only `.claude/skills/fungi-bug-hunt/`, commit on the hunt branch, push it,
    then `git checkout -B w<card>-merge origin/ls/v5-demo`, `git merge --no-ff <hunt branch>`, check
    `git diff --name-only HEAD^1 HEAD` lists only skill files (abort if not), `git push origin HEAD:ls/v5-demo` (no force),
    check out the hunt branch again and delete the temporary branch. No merge gate: no game file changed and the gate
    logs cover this tip. Re-check the Pick v3 hashes on origin after.

### Checklist
- [ ] Hunt branch at the tip of origin/ls/v5-demo; Pick v3 hashes match before.
- [ ] PLAY files, LEDGER s1 and s4, BUGS-LUKE read; Luke's reports mapped to walks.
- [ ] Last gate's suite counts, failures and reruns copied (or suites run if the tip has no gate).
- [ ] One build-for-testing inside the Xcode lane lock; every xcodebuild after it inside the lock.
- [ ] Every loop walked; at least one walk on the real yard; relaunch mid-step; home screen and back; taps during glides;
      double tap at a fixed point on every button that spends coins or relabels in place.
- [ ] Contact sheets, console scan, crash reports (mid-run and end), perf notes copied.
- [ ] Blind Opus-medium look on the stills; its top 5 triaged.
- [ ] Ranked list with proof, verified/GUESS causes, red-test names, folds; three lines for Luke; mailed.
- [ ] Must-fix cards filed in rank order (or "no must-fix").
- [ ] Derived data cleaned; `git status` shows only `build/`; Pick v3 hashes unchanged.
- [ ] Skill commit pushed; skill-only merge into ls/v5-demo; name-only list is skill files only.

### Lessons (15 Nov 2026, W237)
- **Slow:** the real yard loads in 20.8 s per launch (7.27 M triangles), so real-yard walks cost about a minute each;
  the slowest gate tests are `noStandCanBeSeenThroughFromAnyCamera` (975 s) and `OregonStandsTouchTest` (358 s).
  Reusing the gate's suite logs was the biggest saving; the whole hunt took 51 min.
- **Found by the method, not the tests:** both must-fix finds (the shed double tap buying the 3,000 upgrade, and the
  real yard held in memory at 1.18-1.43 GB) came from walks no touch test does: a double tap at a fixed point and the
  real yard. Keep both in every hunt.
- **Not reached on 15 Nov:** the blind look (that run had no agent tool; it ran afterwards on the same stills, so plan
  it as its own step with an agent); own walks of the forest's three viewpoints with a pick and basket, decorations
  refuse and move, basket to Lab and Shelf, agar plate and hood copy, freezer store and pull, building the other beds
  (only the gate's green touch tests cover them); a relaunch mid-pick, mid-hood-cut and mid-freezer-rack-out; fresh save
  and demo for every loop (travel ran in demo, loops on a fresh save); anything on the phone (frame rate, memory,
  B12 the black map, haptics, touch feel).
- **The blind look raised leads the hunter's list did not have** (a near-black forest at 0 fps after walking in then
  another pin; the freezer still byte-identical to the fridge still; basket and coins at 0 and no DEMO badge after a
  relaunch; the Back button cut to "B..." beside the gems pill). Give the blind looker the "not bugs" list (seed time
  skip) so it does not rank seed artefacts, and triage its top 5 before filing.
- **The Simulator cannot prove the phone look:** "only 31 buffers are supported in the simulator" and failed
  SurfaceShaderOpaque pipelines mean some materials do not draw. Phone-only suspicions (B12) stay GUESS until a
  phone run with the W208 perf notes; a Simulator memory warning after the real yard is the cheap next check.
- Two RealityKit crash reports from earlier runs (USD import, EXC_BAD_ACCESS) were in DiagnosticReports before the hunt:
  note the hunt's start time and count only reports after it; list older ones as leads.

## Self-improvement
End every run with the loop in `../SELF-IMPROVE.md` (retro -> LESSONS.md + METRICS.csv, promote, prove on the golden case, commit, prune). Gates and Luke's rules are never changed by it.
