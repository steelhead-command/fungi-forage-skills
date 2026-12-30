---
name: fungi-playthrough
description: Play every stage of the Fungi Forage V5 game (FungiV5, RealityKit) in the iOS Simulator like a player - launch, both maps, a stand and a pick, leaving, cottage, yard, the lab's dish path (find to dish, Send to incubator, Ready to cut, fridge both ways, freezer tube and thaw), every inoculation route, breeding and the DNA bench, grow rooms, closing and reopening - with the named touch tests plus the skill's own walk runner, stills at each step, the numbers line, wait times and memory, then a ranked finds report with stable keys, folded into existing cards, and split per lane (lab to the mini, travel/home/forest to the MacBook). Use for "playthrough", "play the whole game", "walk every stage", "run the playthrough on tonight's tip", a second hunt on a beta candidate (W237b), or checking what a player hits after a merge. FINDS only; never fixes. Not for the old 2D app (fungi-bug-hunt top part) or a single bug fix (fungi-bug-fix).
---

# Fungi playthrough (V5)

Version 1.1, Wed 18 Nov 2026 (W98: console scan, default list, walk P's leave line). Version 1.0, Tue 17 Nov 2026
(W93, MacBook lane; run 1 on ls/v5-demo @ 159d9ebf). Serves V155 and V154.

Changes in 1.1 (W98, from run 2's report):
- **Console scan:** only the game's own error and fault lines (type E or F), never a `com.apple.dt.*` line (the test
  runner lives inside the game's process). `console-counts.txt` counts each message (numbers read as N), most common
  first; the report quotes its top lines. `scripts/console-scan.zsh` does both and can be fed a saved log.
- **Default list:** W272 x2 and W92 x3 first (where run 2 put them by hand); LabSyringeSeal, W244 bed pull and W95
  garden slabs right after the lab block. 44 jobs (32 tests, 12 walks); a deadline cuts the tail (walks N, G, B), not the lab.
- **Walk P:** after Leave lab it waits for the map (where this walk entered the lab from) and logs
  `wait leave lab -> map <s>s ok|TIMEOUT`; the old line waited 30 s for the cottage the game rightly never showed.
Luke, V155: "a playthrough skill that could emulate a user going through all the stages of the game: 1. noting the bugs
2. taking screenshots 3. sending that back to the front desk on the mini 4. running dual parallel build fixes for that".
This skill does 1 to 3; the fixes (4) are the lanes' own cards, fed by the per-lane list at the end of each report.

Builds on the repo skill `fungi-bug-hunt`, part "V5 hunt (RealityKit game)": its rules and lessons hold here too.

## Files
- `runner/` the walk runner: a tiny XcodeGen project (empty host app + UI-test bundle `PTWalks`, class `Walks`,
  `CODE_SIGNING_ALLOWED: NO`) that drives the INSTALLED game by bundle id `com.thundergrouse.fungifriends`. Not in the
  game's targets. Copied 17 Nov from the mini's uncommitted W237 hunt runner (`wt-v5-demo-skills/build/w237-xcui`) and
  extended with `testP_LabDishPath` and the `timed(...)` helper. Never generate the project in place: the run script
  copies `runner/` to `<runner dd>/src` and generates there.
- `scripts/run.zsh <game worktree> <game derived data> <out> [<runner dd>]` the whole run as ONE lock job.
- `scripts/console-scan.zsh <out>` reads a compact `log show` on stdin; writes `console-errors.log` and
  `console-counts.txt`. Test it on a saved log: `zsh console-scan.zsh <folder> < <saved log>`.
- `scripts/sheet.py <stills> <sheet.jpg>` contact sheet grouped and labelled by stage (renames xcresult attachments
  to their human names first).

## Rules
- **Finds only.** No game file changes, ever. The skill's own files are the only commits; `git diff --name-only
  origin/ls/v5-demo` lists only `.claude/skills/fungi-playthrough/...`.
- **Silent, stills only.** Every walk launch carries `-silent -soundOff` (the runner adds them). Stills, never screen
  recordings (V130). Note: the game's own touch tests launch with `-silent` only (their code, not ours): the game is
  silent either way; list it, do not "fix" it from here.
- **Never Luke's phone.** No devicectl, no install, no launch on the phone.
- **One Simulator, inside the lock.** MacBook: "iPhone 17 Pro EngineLab" YOUR-SIMULATOR-ID. Mini:
  the lane's kept Simulator. Never put xcodebuild on the lock's command line: write a zsh script, then
  `cd <worktree> && FGC_WAIT=120 zsh .claude/skills/fungi-game-check/scripts/lock.zsh run <job> zsh <script>`.
  Take the lock ONCE for the whole run (build, touch tests, walks). The script ends with `xcrun simctl shutdown all`.
- **Pick v3 read only.** The run script writes `hashes.txt` before and after (must start ed71b67de329, 75064f3a7399,
  90a8e79e62b5).
- **Every cause is marked** verified (file + function read) or GUESS (+ the step that would check it).
- **Fold, do not duplicate (V111).** A find already covered gets one line on its card or report, not a new card.
- **Test seeds are not player bugs.** `-labTest`, `-coldTest`, `-growTest`, `-pairTest`, `-crossTest`, `-allFinds`,
  `-homeTest`, `-logBedTest` seed or skip time (not saved). Seed artefacts go to NOT-BUGS.md, never ranked.
- **The game build is read only.** Build a worktree that stays unchanged (detached at the tip). The touch tests write
  their own `shot(...)` stills into `<worktree>/build/<card>-shots/` (untracked); the script also exports every
  test's attached stills from its result bundle, which is the copy the report cites.
- Logs are thousands of lines: write to files and grep, never read whole.

## Stages A to L (what a player does; the job that covers it)
| Stage | What | Covered by (run 1 order) |
|---|---|---|
| A | launch, first card, cottage | walk A, DemoTouchTest |
| B | map: both maps, a pin, a stand row | walk A, LoopTouchTest, MapReturnTouchTest |
| C | a stand: viewpoints, one pick, basket tag | LoopTouchTest, DemoTouchTest, walk G (views in a glide) |
| D | Leave, the card, the summary in the cottage | LoopTouchTest, MapReturnTouchTest |
| E | cottage: map table, shelves, door | walk A, HomeTouchTest |
| F | yard with the real art (`-yardArt`): bird's-eye, door, basket pop, slip, beds, stall, lab marker | walks I, J, K; HomeTouchTest, LogBed, ChipBed, FarmStand tests |
| G | lab: every station | walk P, LabTouchTest/testStorageToLabAndEveryStation |
| H | dish path: find to dish, Send, Ready to cut, to fridge by hand and by button, tube to freezer, thaw, bin | W261, W270 x3, W214Carry x2, W214Tube, LabTouchTest agar chip; walk P (waits, list on arrival, thaw twice) |
| I | inoculation: bag from a dish, bag from a syringe, bed from a dish, from a finished breed | LabTouchTest grow bag + syringe, LabBagSeal, W263 x2, LogBed, ChipBed |
| J | breeding and the DNA bench | W212c cross dish, W263, DNABenchTouchTest |
| K | grow rooms old and new (`-growTest`, `-newGrowRooms`), cart | walk E, HomeTouchTest outbuilding |
| L | close mid-step and reopen; home screen and back | walks C, F, K |
Lab first (Luke's lab words come first, V154). The job list in run.zsh is in priority order, so a deadline cuts the
tail (spend taps, glides, travel pairs), never the lab.

## Recipe
1. **Read first:** the card; the night plan's lab section (what the game does today, the known gaps G1...); the last
   playthrough report and `tasks/HUNT-V5-*.md` (do not re-report their finds as new); NOT-BUGS.md of the last run.
2. **Worktree and build:** a detached worktree at the tip under test, with warm derived data if the gate built the same
   tree (a warm build-for-testing takes minutes; cold up to 25 min [p]). The script runs `xcodegen generate` only if the
   project is missing, so a tree the gate generated stays as it was.
3. **Check the runner builds** (about 5 s, a short lock job) before the long run: generate in `<runner dd>/src`, then
   `xcodebuild build-for-testing -scheme FungiPlaythrough`.
4. **The run, one lock job** (writes a launcher that waits for the lane's slot, then takes the lock once):
   ```
   DEADLINE_MIN=48 zsh .claude/skills/fungi-playthrough/scripts/run.zsh <game wt> <game dd> <out> <runner dd>
   ```
   Order inside: Pick v3 hashes; crash-report list; build-for-testing; runner build; then the JOBS list (named touch
   tests by `test-without-building -only-testing:FungiV5UITests/<Class>/<test>`, walks by
   `-only-testing:PTWalks/Walks/<walk>` with `TEST_RUNNER_PT_OUT` and `TEST_RUNNER_PT_EXTRA=-debug`); after each job a
   line in `timing.tsv` and, for tests, `tests.tsv`; after all: console scan, new crash reports, perf notes from the
   app container, hashes after, sheet.jpg, `simctl shutdown all`. Past the deadline the rest is listed in
   NOT-WALKED.txt.
5. **Read the outputs, not the logs:** `tests.tsv`, `timing.tsv`, `pt-lines.txt` (grep `wait `, `mem`, `TIMEOUT`,
   `NO `, `MISSING`), the failing tests' `** TEST FAILED **` lines and `XCTAssert` messages
   (`grep -E "error: .*XCT|failed -" logs/test-*.log`), `console-counts.txt` (top lines with counts go in the report) and `console-errors.log` (grep terminat/jetsam/memory),
   `crashes/`.
6. **Look at the stills** (sheet.jpg, then the full still for anything odd). Optional but advised: the blind look, a
   separate agent that sees only the stills and NOT-BUGS.md and lists its top 5 (W93 step 4; the desk runs it).
7. **Rank and key every find** (format below). Before calling one new, search its key's words in: open cards
   (`tasks/W*.md` with status waiting, claimed or running), `LEDGER.md` section 4, `tasks/BUGS-LUKE-1110.md`,
   `tasks/HUNT-V5-*.md` and earlier playthrough reports. `grep -il "<word>" tasks/W*.md | xargs grep -l "status: \(waiting\|claimed\|running\)"`.
8. **Write the run folder:** REPORT.md, NOT-BUGS.md, sheet.jpg, stills/. The desk (the lane's main session) copies it
   to the board as `sheets/playthrough-<date>-<n>/` and sends the mails; a skill writer never writes on the board.
9. **Lessons:** add what the run taught to Lessons below; commit the skill; push.

## Per stage it records
Stills at each step; the numbers line (`-debug`: load, fps, triangles, `mem`); the wait from tap to the place showing
(`PT|<walk>|wait <what> <s>s ok|...` from `timed(...)`, and the walks' own `waitFor`); memory after (the `mem` field;
perf notes in the app container); pass/fail and seconds of every named touch test (`tests.tsv`); step counts and any
step that needed a guess (say so in the report).

## Report format (REPORT.md)
1. Three plain lines for Luke: no code, no file names, no test names.
2. Run line: tip, Simulator, start/end, lock job name, Pick v3 hashes before/after.
3. Finds table, rank order (crash, broken rule, blocked loop, a look Luke rejected, polish), one row per find:
   rank | stable key | lane | steps (launch flags) | should happen (decision row or card, quoted) | what happened (numbers)
   | proof (still + log line) | cause verified/GUESS (+check) | test that would be red | covered by <card/report> or new
4. Touch tests: passed / failed by name, seconds. Console: the top lines of `console-counts.txt` with counts.
5. Stages walked and not walked (and why).
6. Per lane: lab finds for the mini (W272 or its own numbers, V101); travel, home and forest finds for the MacBook lane;
   per lane the cards a fold line should go to and the must-fix finds with no home.
7. Cost: minutes by step from `timing.tsv`.

**Stable key:** `place / step / symptom`, lower-case words, no ids or numbers, e.g.
`incubator / arrive / dish list opens by itself`. The same bug gets the same key in every run, so runs can be compared
and folds found by grep.

## From find to card, without duplicates
1. Grep the key's words (and one synonym each) in the five places in Recipe step 7.
2. Covered: write "covered by <card or report>" and the one fold line the desk should add to its Resume note. No card.
3. Not covered and must-fix (crash, broken rule, blocked loop): "new"; the desk files it in its lane (lab -> the mini
   numbers its own, V101; the rest -> the MacBook lane).
4. Polish with no home: report only.

## Two-lane hand-off
- Lab finds (hood, incubator, fridge, freezer, bench, DNA, bags, breeding) -> the mini, by the desk's mail.
- Travel, map, forest, cottage, yard, beds, stand, grow rooms -> the MacBook lane.
- The report's last section lists both, with fold targets, so the two lanes can fix in parallel (V155 point 4).

## Checklist
- [ ] Skill branch from the tip; worktree for the build detached at the tip and unchanged.
- [ ] Runner builds (short lock job) before the long run.
- [ ] One lock job for the whole run; DEADLINE_MIN set from the lane's slot.
- [ ] hashes.txt before = after = ed71b67de329 / 75064f3a7399 / 90a8e79e62b5.
- [ ] tests.tsv, timing.tsv, pt-lines.txt, console-errors.log (no `com.apple.dt.` line), console-counts.txt, crashes/, perf-notes/, sheet.jpg present.
- [ ] Every find ranked, keyed, searched in the five places, marked covered or new, lane named.
- [ ] NOT-BUGS.md written (seeds, placeholders, Luke's rulings).
- [ ] REPORT.md with three plain lines, finds, tests, stages not walked, per-lane list, cost.
- [ ] Skill commit pushed; `git diff --name-only origin/ls/v5-demo` lists only skill files.

## Run 2 and later
On a later build: a worktree detached at that tip, its derived data, a new output folder, then (one lock job):
```
cd <any worktree with fungi-game-check> && FGC_WAIT=120 zsh .claude/skills/fungi-game-check/scripts/lock.zsh run mbp-w93-run2 \
  zsh <script.zsh>     # the script holds the one line below
DEADLINE_MIN=48 zsh <skill>/scripts/run.zsh <game wt> <game dd> <out>/run2 <out>/dd
```
Run 3 (W98, out night-run/gate/playthrough/run3), the launcher script holds:
```
DEADLINE_MIN=50 zsh <skill>/scripts/run.zsh <game wt> <game dd> night-run/gate/playthrough/run3
```
One extra yard walk alone, after it, on the same build (its own folder so it does not overwrite run 3's files; W94's
touch test goes first in the full run, with `FIRST_JOBS="t:<W94 class>/<test>"` in front, only if W94 is in the build):
```
SKIP_BUILD=1 JOBS="w:testI_RealYardMemory" PT_EXTRA="-debug -fastYard" \
  zsh <skill>/scripts/run.zsh <game wt> <game dd> night-run/gate/playthrough/run3/fast-yard
```
`PT_EXTRA` replaces the default `-debug`, so keep `-debug` in it; the runner appends its words to every walk's launch.
Add `PT_EXTRA="-debug -yardArt"` for the real-yard walk (V155 run 2: the real yard, the home kept, the lab warmed);
the walks that already pass `-yardArt` keep it.

## Lessons
Run 1, Tue 17 Nov 2026, MacBook, 159d9ebf: 42.4 min in the lock (tests 22.6, walks 19.7, build 0.6 warm), 24/24 tests
and 12/12 walks passed, 0 crashes, no new must-fix.
- **The mini's runner built here unchanged** (Xcode 27.2, other Simulator): only names were changed. 5 s to build.
- **zsh: never put a quoted default inside `${=...}`** (`(${=VAR:-"a b"})` stays one word). Assign the default to its
  own variable, then `JOBS=(${=${JOBS:-$DEFAULT_JOBS}})`. Run 1 lost 51 s on this; test the job split before the slot.
- **Each named test costs about 15 s over its own time** (install, launch, result bundle): 24 tests took 22.6 min.
  Priority order in JOBS mattered less than feared: the whole list fitted in 42 min.
- **The console lives in the Simulator:** `log show` on the Mac found 0 lines. Use `xcrun simctl spawn <udid> log show`
  before `simctl shutdown` (fixed in run.zsh after run 1; not yet proven).
- **The perf-notes file keeps every run in the container** (run 1 found 13:06 UTC notes at 8,900 MB from another run):
  filter by time after the run's start (`perf-notes/run-start-utc.txt`).
- **The freezer has no station chip:** a walk reaches it by Back to the room, then a tap on `top freezer_80` or
  `at freezer_80`; the seeded tube sits in the rack whose `rackN ... n1` count is 1, not rack 0. Read the line, do not guess.
- **"To fridge" shows only after a row tap** in the incubator list (W270): a walk must tap the row first.
- **Touch tests launch with `-silent` only** and write their `shot(...)` stills into the built worktree's
  `build/<card>-shots/`; the run folder copy comes from `xcresulttool export attachments` (named by sheet.py).
- What walks found that tests could not: the real yard's memory (1.2-1.34 GB, and 798-943 MB at a cottage launch since
  W240b warms the yard) and the step counts and guesses in the freezer path. Keep walks I, K and P in every run.

Run 2, Wed 18 Nov 2026, MacBook, 12f2d6e3: 47.8 min (2,870 s), 27/27 tests and 12/12 walks passed, 0 crashes.
Lessons, Wed 18 Nov 2026 (W98):
- **A word filter on the console matches the log's own columns:** "fault" is inside the category `Default`, so 2,519 of
  run 2's 3,000 kept lines were XCTest's `[com.apple.dt.xctest:Default]` chatter, logged in the game's process. Filter
  on the message type (E, F) and drop `com.apple.dt.*`; never on words. On run 2's saved logs: 2,372 game lines, 0 runner.
- **A walk's "wait for X" must name where the game should go, read from the game:** leaving the lab clears only the
  lab flag, so the game returns to where the lab was opened. A 30 s wait that ends on the right screen is the walk's
  error; a wait that times out on every run is a find to check against the code before ranking.
- **Time the list from the last run's timing.tsv before a slot:** run 2's list took 47.8 min; W92 split in three
  (+~20 s) and three more tests (~45 s each [p]) make about 50.5 min. The deadline is checked before each job, so at
  DEADLINE_MIN=50 the last walk (B, ~46 min in run 2) still starts and the run ends near 51 min; a slower build cuts B.
- **2026-11-30 (W134): a double-tap find that passes in a fresh Simulator can still be real.** Walk M's two taps,
  sent 0.15 s apart, reach the game about 0.5 s apart even in the stand-in yard (the touch runner waits between
  taps); a guard timed by the clock has only ~0.1 s to spare, so a busy, never-restarted Simulator tips it over. The
  red test holds the screen on purpose (`-buyHoldMs 1000`, tests only) instead of hoping for a slow run.
