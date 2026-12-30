---
name: forest-light
description: "The baked light of Fungi Forage's forests: which pieces the game lights in colour and which in one-channel grey (per forest), where the 2.2 power and the gain meet the colour, how much memory the light pictures take, a seconds-long check that flags a tint the game would throw away (the lost-colour check), and a kit that holds a real-game still against a Blender still with numbers (the truth check). Use before tinting, darkening or brightening anything in a forest's light pictures, before showing Luke a Blender picture as 'what the game draws', and before anyone adds coloured light. Not for making shade (ground-shadows), measuring his footage (field-intake), the bake and export recipe (blender-to-phone), fog and sky numbers, sun shadows, live lights or films."
---

# forest-light

## What this skill does for the game's look (plain words)

- The game has no lights. All light and shade is painted into **light pictures** in Blender.
- The game shows some pieces in **coloured light** and the rest in **grey light**.
- If green is painted into a grey-lit piece's light, **the game throws the green away.** That happened to moss round b on 19 Dec. It was found only in the Simulator.
- This skill says, for each forest, **which pieces get colour and which get grey.**
- It has a check that takes seconds. It **flags a tint the game would drop**, before any picture is drawn.
- It keeps a **memory table** of the light pictures. Nobody adds coloured light without counting it first.
- It has a kit that puts **a real-game picture beside the Blender picture and gives numbers.** So a picture shown to Luke is what the game draws.
- Tried on the stored pictures of 19 Dec, the kit **fails the Blender picture that lied** (moss round b, old tool) in all three views and **passes the one that told the truth** (round c) in all three.
- Nothing in the game changes. The light stays baked. No lights run on the phone.

Version 0.1 (draft on the board), Sat 19 Dec 2026. Card W1124 made the rule page, the tables and the lost-colour check (v0); card W1125 added the truth-check kit and the golden case (v0.1), and took in W1092's result (the honest still tool, 23:55). Made for V350, on Luke's yes V362. Not yet in the game repo (W1069 moves it to `.claude/skills/forest-light/` on branch `ls/skill-ground-shadows` [p]).
Source: `B/plans/PLAN-light-skill-1219.md`. Short names: **B** = `Mushroom-Game/handoff/foliage/board` · **G** = `Mushroom-Game` · **NW** = `G/night-run/wt/sunday-candidate` (branch `ls/sunday-candidate-5` at 3a3e13e14, the game line).
**What works:** the rule (`light_rule.py`, `light_rule.json`), the memory table (`light_budget.py`), the levels table (`light_levels.py`), the lost-colour check (`light_lint.py`), the truth check on stored stills (`truth_check.py`), the golden case. **Written but first run live by W1095 on 20 Dec (3 real runs, all DONE):** `truth_shoot.zsh` (it needs the Simulator seat; its first live use is the next truth card). Its syntax is checked, its self-test passes on a made-up folder with made-up build tools, and its checks-before-the-first-build passed on the real game folder and round c's delivery; it has never built the game or started a Simulator. **Made Sun 20 Dec 2026:** `check.zsh` and `FROZEN.sha256` (the tamper lock, part 11).
**Changed Sun 20 Dec 2026, night (V404 / W1135; V407 upgrade 7):** the rule data follows the game line `origin/ls/v5-demo` at 365a1499d, where **old growth's logs are lit in colour**; the rule counts a piece made of parts the way the game does (old growth 14 slots, not 15); the lost-colour check **measures a light picture that changed size** (it said NOTHING MEASURED); `truth_shoot.zsh` **names the main checkout's lock script** (run from a worktree its header pointed at the wrong lock). Each with a self-test seen failing first. The paths under **NW** above are as W1124 read them on 19 Dec; `light_rule.json` holds today's lines.

Every number marked [p] is a placeholder: a first guess that a measured job or Luke's pick replaces. They are listed at the end.

## 1. When to use, and when not

- **Use it** before any change to a forest's light pictures (a tint, a darkening, a brightening); before a Blender picture is shown as "what the game draws"; when a critic judges a piece's colour; before anyone proposes coloured light for more pieces; when a new forest or a re-bake arrives.
- **It covers:** the light rule per forest; where the 2.2 power and the gain meet the colour; the light pictures' sizes and memory; what a Blender still must do to match the game; the check that a planned tint survives; the check that a still tells the truth; the split of "this gap is a light problem" from "this gap is not".
- **It does not cover:** making shade (ground-shadows does; this skill sits above it and points to it); measuring his footage (field-intake); the bake and export recipe (blender-to-phone); what to dress a forest with (forest-dressing, foliage-recipe); phone measurements (phone-perf); fog and sky numbers (W1098); sun shadows, live lights, films, the yard and the lab.
- Jobs come in through field-intake's template `templates/T10-forest-light.md`.

## 2. Rules (quoted)

- **V350** (Luke, 19 Dec 21:44): "Should we make a light skill for the pipeline". **V362** (19 Dec 23:21): "Yeah, I want you to build the light skill."
- **V327**: "do we have a specialized shadow skill that's honed in on our game and art style and workflows? ... I think that's a piece of puzzle that we can optimize".
- **V333**: "a dedicated pathway that is fine-tuned over time to make sure that my photos get textured and added into the game with the most amount of accuracy".
- **V347**: "schedule in the optimizations into the code book ... to make sure that runs efficiently and looks great".
- **V346**: "We should analyze the best renders with a critic agents honed in on iOS app development and the methods we build our game".
- **V290**: "the real thing I need to confirm is a render ... that we can overlay into the app".
- **V194 / V320**: each new look goes to him as pictures; it joins the game only on his go.
- **V332**: "Texture and shading context". **V268**: his footage judges colour and look; frames are not cut into textures without his words.
- **V360**: his Norway footage is a design reference for the Oregon forests (measured targets), never a texture source there.
- **V409** (Luke, 20 Dec 16:28): "The texture files can be used both for Norway and Oregon because the ecotype is the same." It replaces the V360 bar in the line above ("never a texture source there"). A light job still takes numbers from his footage, no dots; a texture still needs his yes for that file and that forest (V268).
- **V44**: "No live lighting, no other render path". Every bit of light is painted beforehand.
- Locked files never change: `Baked.usda`, `PickV3.swift`, `PickV3Support.swift`.
- Caps: old growth 1,488,000 triangles and 553.0 MB of pictures. Art is never compressed or saved again without his yes.
- No downloads, no installs. One heavy job a Mac (take the seat). Every launch `-silent -soundOff`. Never Luke's phone. Never mute or unmute the Mac.
- Before each run read `df -m /`; stop under 50,000 MB free.

## 3. The light rule on one screen

- The screen draws **colour x light^2.2 x gain, then fog**. Gain is one number a forest: old growth 18.97, new growth 47.24, third forest 19.58.
- The game re-reads a light picture **in full colour** for:
  1. a piece named `ground_...` (and everything under it);
  2. a piece named `cards_...`, **only in forests whose card light is on** (old growth and the third forest);
  3. the piece named exactly `logs`, **only where the forest file holds a picture named `logs_tile`** (new growth; **old growth since W1135, Sun 20 Dec 2026**, whose sharper logs carry `logs_tile`). Every forest's loading call asks for log light now; the picture in the file decides.
- **Everything else gets one channel: the light's brightness.** Bark, the 3D crown pieces, the third forest's logs (its file holds no `logs_tile`), the wall, mushroom home litter, the mushrooms themselves.
- **A piece made of parts counts one slot a part.** Old growth's `logs` is one piece in four parts: the game counts 4 slots there, 14 in all.
- The light picture is found by the piece's **name**, not by what the forest file wires.
- **Floor colour off changes only new growth:** its floor and logs go grey.
- A forest is **never** moved in or out of the fern list to change its light: that list also picks the loader.
- The game has **one fog and one sky for every forest.** It reads no forest file's own (W1092).
- **GUESS (W1092, 19 Dec):** where the game lights a piece in colour, the light's colour comes out **stronger than its stored numbers**, as if they were Display P3 numbers (new growth's floor about 6 levels redder). Measured in the Simulator on three views and two forests; the cause is unproven and nobody has looked on a phone. A plain grey shade is not affected.

| Forest | Pieces | Colour light | Grey light |
|---|---|---|---|
| Old growth D1S1 (da371a1e7ce1, since W1135) | 27 | **11 pieces, 14 slots:** four `ground_` pieces, six `cards_` pieces, `logs` (one piece in four parts) | **16:** ten `bark_` pieces, `wall`, five 3D crown pieces (all on `bark_lm`) |
| New growth D1S2, Floor colour on | 31 | **5:** four `ground_` pieces, `logs` | **26:** eight `cards_` pieces, nine `bark_` pieces, `wall`, eight home-litter pieces |
| New growth, Floor colour off | 31 | **0** | **31** |
| Third forest D5S2 | 23 | **8:** four `ground_` pieces, four `cards_` pieces | **15:** seven `bark_` pieces, `logs`, `wall`, six home-litter pieces |

Every file and line, the memory table and what is still a guess: `references/light-rule.md`. This page overrides `blender-to-phone/SKILL.md` line 35 (it says the app samples the light in full RGB; the app does that only for the colour-lit pieces).

## 4. The numbers

| Number | What it is | Seen on 19 Dec |
|---|---|---|
| **Lost-colour number** | The colour a grey read would drop from a dot: the largest gap between one of its three channels and its brightness, in levels of 255. Taken at the 95th dot in 100 | Old growth's bark light, its own: 8.6. Round b's new dots: 27.5. Round c's: 8.5 |
| **Green share** | Share of dots with G over 1.04 R and over 1.15 B | Bark light's own 0.8 %. Round b 33.2 %. Round c 1.1 % |
| **Truth difference** | Game still against Blender still, mean colour of a named box, in levels of 255 | W1085's lying pair: 8.1, 6.5, 3.5 at the worst box of the three views. W1086's true pair: 1.0, 1.9, 2.3 (measured, W1125) |
| **Green dots, game over still** | Dots that changed by more than 14 levels against "before" and are green, counted in the moss box and in the frame | Moss box: lying pair 0.65, 0.56, 0.64; true pair 1.04, 1.00, 1.01. Frame: lying pair 0.90, 0.87, 0.63; true pair 1.07, 1.07, 1.02 |
| **Brightness steps** | Stored levels the middle half of a light picture's dots spans | Near floor: 13.3, 9.7, 24.1 (old growth, new growth, third forest) |
| **Colour strength** | (highest - lowest) / highest of a picture's mean colour | Near floor light: 0.21, 0.37, 0.46 |
| **Light memory** | MiB as held: colour-read x4 bytes a dot, grey-read x1 | 168, 165.25, 174 MiB. **Old growth since W1135: 213 MiB** (the log light, 3584 x 3584, is held in colour: 49 MiB; measured Sun 20 Dec on da371a1e7ce1) |

Brightness = 0.2126 R + 0.7152 G + 0.0722 B of the stored values. The one channel the game reads is the light's brightness, not its red (measured, `B/RESULT-W1082.md` line 334).

## 5. Recipes

- **R1. Add shade to a floor.** Run ground-shadows. The floor is colour-read; a multiply of 1 or less survives both readings (W1066's test is green with Floor colour on and off).
- **R2. Darken trunk feet.** Bark light is grey-read. Darken in grey only. First count whether the dots are shared between trunks (W1067's step 0). The lint must say "grey only". Stills with the honest tool, not `shade_stills.py`: that script reads the still kit at commit f5591b755, older than the game-light switch. Examples: W1067, W1104.
- **R3. Tint something.** Ask the rule first (`light_rule.py`). A colour-read piece: tint its light; expect the game to draw the tint stronger than its numbers (W1092's finding, cause a GUESS), so check it in the Simulator. A grey-read piece: the colour goes into the colour picture or onto the piece's own faces; the light may only go darker or lighter. First job: W1073.
- **R4. Check a new look in the real game before asking Luke.** Lint, then a game-light still, then the Simulator pair, then the numbers, then the sheet GAME BEFORE | GAME AFTER | BLENDER. V290 is why.
- **R5. Make a Blender still that matches the game.** The twelve points of `references/still-must.md`. Since W1092 the tool on the mini's hub (`ls/still-tool-game-light` at 79bf37405) does it with no switch; the MacBook's own copy is still the old tool.
- **R6. Change which pieces get coloured light.** Done once: W1135 gave old growth's logs colour light (Luke's yes V386; test `testOldGrowthsLogsAreLitInColourAndTheThirdForestsAreNot`). Otherwise a code card, **held**, not planned here. It needs: the memory what-if row (`light_budget.py`); a pixel-format unit test like `testNewGrowthsLogsAreLitInColour`; phone numbers; Luke's side-by-side, because every trunk's tone changes. Never done by moving a forest in or out of the fern list.
- **R7. Fog and sky.** Pointer to W1098. The still must use the game's fog (`references/still-must.md`, point 6).
- **R8. A new forest or a re-bake.** Pointer to blender-to-phone. `light_levels.py` is the check; `light_rule.py` must know the forest (add its row to `light_rule.json`).

## 6. The job loop (every job, in order)

1. **Freeze the input.** Record the forest file's sha256. Never work on the game's copy.
2. **Ask the rule.** `python3 scripts/light_rule.py <forest file>`: colour or grey for each piece you will touch.
3. **Make the change** (another skill's work: ground-shadows, the art chain). Pictures only until Luke's yes.
4. **Lint.** `python3 scripts/light_lint.py <game line's forest file> <changed forest file>`. LOST COLOUR = report to the front desk before any Simulator time.
5. **Game-light still** with the honest tool (`references/still-must.md`).
6. **Simulator truth check** (the card must hold the seat and the one-heavy-job lock): `scripts/truth_shoot.zsh ... --check-only` first, then without it, then `scripts/truth_check.py` for each view. Shoot the "before" view twice and pass the second with `--repeat`.
7. **Sheet to Luke:** GAME BEFORE | GAME AFTER | BLENDER, plain words first, with the numbers.
8. **Retro:** one block in `LESSONS.md`, one row in `METRICS.csv`, a line in `CHANGELOG.md` if a script changed.

## 7. The checks, with pass marks

| # | Check | Script | Pass |
|---|---|---|---|
| 1 | **Names.** Every colour-lit piece's light picture found by name is the one the forest file wires | `light_rule.py` | 0 wired to another picture |
| 2 | **Console.** The computed totals equal the game's own console line | `light_rule.py [--console-log]` | Old growth 14 / 5 (10 / 4 before W1135 lit its logs in colour), new growth 5 / 4, third forest 8 / 4 |
| 3 | **Code.** The lines the rule was read from have not moved | `light_rule.py --check-code <game worktree>` | 24 of 24 the same |
| 4 | **Lost colour, new dots in empty room** of a grey-read picture | `light_lint.py` | Dropped colour at the 95th dot no more than the picture's own + 2 levels [p]; green dots no more than its own share + 5 points [p] |
| 5 | **Lost colour, dots over held light** of a grey-read picture | `light_lint.py` | Dropped colour at the 95th dot does not rise by more than 1 level [p] |
| 5b | **Lost colour, a grey-read picture whose size changed** (no dot can be held against the dot it was) | `light_lint.py` | Measured as a whole picture: every dot that holds light after, against the picture's own numbers before, **with check 4's marks** (plus 2 levels [p], plus 5 points [p]). It says how many dots it measured. Brighter dots and new black dots are not counted for it: read `light_levels.py` |
| 6 | **Brighter dots, new black dots** | `light_lint.py` | Reported with counts |
| 7 | **Light memory** | `light_budget.py` | A table; the cap's sum equals the scene file's number |
| 8 | **Brightness steps** | `light_levels.py` | A flag under 20 levels [p]; not a fail (a known limit) |
| 9 | **Truth.** Game still against Blender still | `truth_check.py` | Every box within 2.5 levels [p]; green dots, game over still, 0.85 to 1.15 [p], **in the moss box and in the frame** (the frame count alone passed the lying still in two of three views). A view with a line that measured nothing does not pass |
| 10 | **Left as found.** The game folder after a swap-and-shoot | `truth_shoot.zsh` | HEAD, `git status`, `git diff`, the locked files and the forest files the same before and after; the Simulator left with the game-line build and shut down |

- **Every check line says how many things it measured. 0 measured prints NOTHING MEASURED, never PASS.**
- **The lost-colour check reports and flags.** When another card uses it (W1102, W1105, W1106, W1113, W1116, W1073), LOST COLOUR is reported to the front desk; it does not stop that card by itself. **It becomes a hard stop only after its pass marks have held on two more deliveries** (front desk, V362). Tonight's marks come from one pair of moss rounds and one shade job.
- It never judges by a plain before/after count: both moss rounds wrote every changed dot into room that was empty before.

## 8. The scripts

Run every script with plain `python3`, **never `python3 -I`**: on this MacBook numpy lives in `your Python folder`, which `-I` hides; PIL is in Homebrew's Python. Nothing is installed. Each script is niced by itself, holds one light picture at a time (the lint holds that picture's before and after copies), stops itself above 2 GB [p] (`--max-gb`), and prints its peak memory last. Each has `--selftest` on made-up pictures (`truth_shoot.zsh --selftest` runs its whole flow on a made-up folder with made-up build tools).

| Script | Does | Notes |
|---|---|---|
| `scripts/light_rule.py <forest file> [more] [--floor-colour off] [--console-log <log>] [--check-code <game worktree>] [--rule <json>]` | For each piece: colour or grey, which light picture, which rule line. The totals in the game's own words. Checks 1 to 3 | Reads the forest file with the USD library, so that part starts itself under Blender's own Python (no Blender window). About 1 s a forest, 30 MB. Also holds what the other scripts share |
| `scripts/light_budget.py <forest file> [more] [--floor-colour off]` | Each light picture: size, PNG or JPEG, colour-read or grey-read, memory as held, empty share. The sums, the cap's sum, the what-if rows | 3 s for three forests, peak 380 MB |
| `scripts/light_levels.py <forest file> [more]` | Each light picture: brightness at the 5th, 25th, 50th, 75th and 95th dot, steps, mean colour and strength, black share, the picture's own lost-colour number and green share | 9 s for three forests, peak 810 MB. Whole-number sums |
| `scripts/light_lint.py <before forest file> <after forest file> [--floor-colour off]` | The lost-colour check: PASS, LOST COLOUR (exit 1) or NOTHING MEASURED (exit 2). A light picture whose size changed is measured as a whole picture (check 5b) | 3 to 4 s, peak 900 MB. MacBook only |
| `scripts/truth_check.py <game before> <game after> <still before> <still after> --boxes <boxes.json or references/golden-case.md> --view <name> [--repeat <second before shot>]`, or `--golden` | The truth check for one view: each box's mean colour in the game and in the still and the levels between them; green changed dots in the moss box and in the frame, game over still; the overlap of the two "changed" masks (reported); what was left out. PASS, FAIL (exit 1, also for a MISSING still) or NOTHING MEASURED (exit 2). `--golden` replays the two stored pairs | Four pictures of one size. The game's buttons and the far backdrop are left out of the frame counts; the boxes file names them per view. It prints which light the rule gives each box's piece. 5 s for six views, peak 215 MB |
| `scripts/truth_shoot.zsh <delivery folder> <plan file> <tag> --worktree <game worktree> --scratch <folder> --sim <Simulator id> [--check-only] [more, see --help]` | W1085's and W1086's swap-and-shoot method in one script: checks first; builds the game as it is; **swap, build and put-back in one step** (the put-back also runs if the build fails or the script is stopped); a last build from the restored tree; shoots a plan on both app copies; leaves the Simulator with the game-line build, shut down | First run live by W1095 (20 Dec). Every path is an argument. **Hold the lock with the MAIN checkout's lock script**; the script prints that line among its checks (a worktree's own copy watches the wrong lock file, W1095). Stops before any build if the delivery differs in more than the forest file and the scene file, if the worktree is not clean, if the Simulator is already running, or if the driver's launches do not carry `-silent -soundOff`. Stills are PNG. Hold the seat and the lock first |
| `light_rule.json` | The rule as data: the three names, the per-forest switches, the pass marks, the code lines to re-check | The control test takes the cards line out of a scratch copy and must FAIL |
| `truth_driver/` | A copy of the small Simulator driver files: `project.yml`, `Host/App.swift`, `UITests/Drive.swift` (the plain driver), `Drive_w1086.swift` (the one that reads a plan; the script lays it in as `UITests/Drive.swift`), and `plan_three_views.txt` | Byte for byte, sums in `references/golden-case.md`. **It opens old growth only** (the forest is written in its two launch lines). A build folder can be cleared; this copy is why |

**Not new, used where they lie:** the honest still tool (`closeup_find1.py`, `gold_view.py` at 79bf37405 on the mini's hub: the game's rule, fog and sky with no switch, W1092); every ground-shadows script; field-intake's `photo_match.py` and `side_by_side.py`.

## 9. Two Macs

- Every script of this skill and the Simulator: **MacBook only.** The Mac mini's own Python has no numpy and its Blender Python has no picture library, and nothing may be installed there. Every delivery is copied to the MacBook anyway.
- Blender stills: whichever seat is free.

## 10. Golden case

- **The lost-colour check** (W1124, prints in `B/sheets/W1124/`): against the game line's old-growth forest file (2a71d11c5c9a), moss **round b is refused** (LOST COLOUR, exit 1: 1,104,008 new bark-light dots lose 27.5 levels against the picture's own 8.6; 33.2 % green against 0.8 %); moss **round c passes** (799,717 dots, 8.5, 1.1 %); **W1064's medium shade** against its `off` file passes on both pictures (floor light colour-read, 139,635 dots; cards light grey-read, 3,846 dots, darkening only, 7.8 down to 6.0).
- **The truth check** (W1125, print `B/sheets/W1125/golden-replay.txt`): W1085's pair (round b in the game against the old tool's still) **fails in 3 of 3 views** (worst box 8.1, 6.5, 3.5 levels; moss box green 0.65, 0.56, 0.64); W1086's pair (round c against the game-light still) **passes in 3 of 3** (1.0, 1.9, 2.3; 1.04, 1.00, 1.01). `python3 scripts/truth_check.py --golden`. Paths, sha256, what is a guess, and how to run it again: `references/golden-case.md`.
- Extra, not in the replay: on W1092's new stills of the same views the honest tool passes 3 of 3 for round b and for round c, and the old tool drawn again fails 3 of 3.
- **The rule on old growth's logs** (Sun 20 Dec 2026, night; prints in `B/sheets/UPKEEP-1220-NIGHT/`): on the game line's old-growth forest file (da371a1e7ce1) the rule gives **14 floor slots, 5 light maps**, which is the game's own console line (`B/sheets/W1135/checks/console_after.log` line 68); the third forest (74c7c247b4ba) stays 8 / 4 with its logs grey. **Control:** with the logs line taken out of a scratch copy of the rule the totals fall to 10 / 4 and the console check FAILS. The 24 code lines are the same on the game line 365a1499d (6 had moved or gone before the data was brought up to it).
- **The lost-colour check on a resized picture** (same prints): W1067's medium file (df9ed49398e3) against W1134's delivery (da371a1e7ce1); only `logs_lm.png` differs, 2048 to 3584. It was NOTHING MEASURED (`B/sheets/W1134/checks/light/lint_medium_to_this.txt`). Now **8,282,137 dots are measured**: a grey read would drop 22.0 levels at the 95th dot against the picture's own 7.8 (mark 9.8), and 17.1 % of dots are green against 6.4 % (mark 11.4 %). With the rule as the game is now (logs colour-read) it **PASSES**; with the rule of before W1135 (logs grey-read, `--rule` on the old data) it is **LOST COLOUR**, exit 1: the grey logs of W1114's warning picture. Paths and how to run it again: `references/golden-case.md`, case 3.

## 11. Improve, and what the improve loop never changes

- Follow the repo's `.claude/skills/SELF-IMPROVE.md` (retro, promote, prove, commit, prune). Prove = the four `light_*.py --selftest` runs, `truth_check.py --selftest`, `zsh -n scripts/truth_shoot.zsh` and `truth_shoot.zsh --selftest`, and the golden case (both parts).
- **Never changed by the improve loop (Luke's OK needed):** the pass marks in `light_rule.json`, the caps, the locked files, the picture-go rule, `check.zsh`, and the rule that 0 measured is never PASS.
- **The lock.** `zsh check.zsh` holds these to their fingerprints in `FROZEN.sha256` (made Sun 20 Dec 2026, V407 upgrade 10). Only `zsh check.zsh --refreeze <row> "<Luke's words>"` records them again, by the session he said it to, never by the improve loop; every refreeze is a line in `CHANGELOG.md`. A skill must never make its own exam easier. What it holds: the rules lines (part 2); the checks and pass marks (part 7); the golden case (part 10); the line above; the pass marks, the green rule and the brightness rule in `light_rule.json` (the forest rows and the code lines in it are not locked: the rule follows the game); the six scripts that carry a self-test; `references/golden-case.md`; `truth_driver/`; the rows `METRICS.csv` held on the day of the freeze; `check.zsh` itself.
- Another skill's files are never edited from here: write that skill's lesson into its own `LESSONS.md`.

## Placeholders: every [p] in this skill

- The reading of "light" as the forests' baked light; the name `forest-light`; every script name; `light_rule.json`; `truth_driver/`; the template name `T10-forest-light.md`; the page names under `references/`; the later branch `ls/skill-ground-shadows`.
- Pass marks: lost colour plus 2 levels and plus 5 points for new dots, plus 1 level for dots over held light; truth 2.5 levels and 0.85 to 1.15; the flag under 20 brightness levels; "brighter" counted over 3 levels; the green rule 1.04 and 1.15; the "changed" rule of 14 levels; the far-backdrop band of the three golden views (rows 140 to 800, set by eye, not proven by a repeat shot).
- The resized-picture check (5b) borrows check 4's marks for the whole picture: a first choice (Sun 20 Dec 2026), from one real pair.
- The 2 GB memory guard; the 50 MB write limit a card; the 50,000 MB disk line.
- The rule that the golden case stores paths and sha256 and no copies.
