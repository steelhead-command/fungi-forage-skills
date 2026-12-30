---
name: field-intake
description: "Take whatever Luke sends from the field for Fungi Forage (photos, videos, a marked-up screenshot, a few words such as 'context' or 'reference'), write down what it shows, what it is for and what he has and has not said yes to, and turn it into ready prompts for the other skills (forest-dressing, ground-shadows, the mushroom skills, the bug hunt, the blind critics). It also owns the one road from his photo to a texture in a phone forest, measuring the game picture against his photo every time. Use for any message from Luke that carries media or the word context or reference. Not for a plain bug report with no media (fungi-bug-hunt) or a film render (blender-render)."
---

# field-intake

Version 0 (draft on the board), Sat 19 Dec 2026, W1070. Made for V333. Not yet in the game repo (after Sunday it moves to `.claude/skills/field-intake/` on its own branch `ls/skill-field-intake` [p]; never main, never `ls/v5-demo`).
Source: `B/plans/PLAN-field-intake-1219.md`. Short names: **B** = `Mushroom-Game/handoff/foliage/board` · **G** = `Mushroom-Game` · **NW** = `G/night-run/wt/newgrowth-wood` · **LIB** = `~/YOUR-FOLDER/Field-Photos` (Luke's field library).

**What works in v0:** the record, the validator with its eight refusals (`intake_check.py`), the frame survey (`frame_survey.py`), the match against the game (`photo_match.py`), the sheet (`side_by_side.py`), the nine prompt templates, five records.
**Not made yet:** `floor_tone.py`, `look_still.py`, `closer_judge.py` (W1073); `tile_cut.py`, `repeat_check.py` (W1074); the save step (W1079, after W1080). **Made Sun 20 Dec 2026:** `check.zsh` and `FROZEN.sha256` (the tamper lock, part 6), `scripts/versions_check.py` and template T11 (several versions a round).

Every number marked [p] is a placeholder: a first guess that Luke's pick or a measured job replaces.

## 1. When to use

- Any message from Luke that carries a photo, a video, a marked-up screenshot, or the word "context" or "reference".
- Run it on every such message without asking (plan Q7, default yes). He gets three plain lines back each time.
- **When not:** a plain bug report with no media (fungi-bug-hunt); a film render (blender-render).

## 2. Rules (quoted)

- **V333** (Luke, 19 Dec): "Do we have a skill dedicated to breaking down my context that I send you and turning it in and digesting it into accurate prompts for other skills to take up? ... a dedicated pathway that is fine-tuned over time to make sure that my photos get textured and added into the game with the most amount of accuracy to recreate the forest that I'm exploring."
- **V332** (Luke, 19 Dec, on IMG_2217): "Texture and shading context". Default taken by the front desk: used to judge and match colour and look; frames are not cut into game textures until he says so in words.
- **V268**: reference images "are for shaping and judging, not for textures (a texture source still needs his yes)". A texture job needs his yes in words, for that file into that forest.
- **V194 / V320**: "each new look goes to him as pictures; joins the game only on his go". No new look in the game before he has seen its picture.
- **V290**: his real go is on the app's own view (a Simulator capture), not only on Blender stills.
- **The art-change rule** (the standing list, `B/DECISIONS-V5.md` line 243): "art never compressed or edited". Until his yes in words to a change, the road makes pictures only and saves no picture of the game's.
- **V41**: "Keep both, and only place them where sources say". Facts only from a source. A species is named only by Luke or by a source.
- **V257**: "The floating logs the critic named stay as they are unless he says otherwise". Lowering logs and piling litter stay held; V327 lifted it for shade on the ground only.
- **V306**: "Definitely, reusing bark for other trees is fine for now, but we'll hone that in later." The one row that allows a photo of one species on another, for bark.
- **V409** (Luke, 20 Dec): "The texture files can be used both for Norway and Oregon because the ecotype is the same." It replaces the V360 bar on Norway pictures as Oregon textures. Still needed: his texture yes for that file and that forest (V268), and a photo of one species only for that species.
- **V82**: prices and chances are not touched.
- No edibility, toxicity, taste or medicine words, anywhere.
- His files are never moved, edited or compressed. The library gets an added copy and added README lines, nothing else.
- Caps: new growth 1,488,000 triangles with 0 spare and 577.1 MB of pictures; old growth 1,488,000 and 553.5 MB. Locked files never change (`Baked.usda`, `PickV3.swift`, `PickV3Support.swift`).
- Never Luke's phone. Every launch `-silent -soundOff`. One heavy job a Mac. No downloads.
- Frames from his videos are for judging colour and shade. They are not textures.

## 3. The desk: from his message to ready jobs

Do these in order. Steps 1 to 6 open no forest file and take no seat.

1. **File it.** His file goes in `B/refs/luke-<name>/` with a README and a 12-frame sheet (the front desk does this on arrival). Record its sha256 and bytes. On a card with his yes for the library: copy it into LIB under a dated folder and add its lines to LIB's README. Compare the README before and after: only added lines.
2. **Survey.** A video: `python3 -I scripts/frame_survey.py VIDEO --out DIR`. It prints a blur score for every frame and keeps the sharpest six, a second or more apart. With no scale cue it prints "no scale"; it never guesses px per metre.
3. **Write the record** in `records/FI-YYYYMMDD-nn.md` (the form is below). Luke's words word for word, with their rows. What he has said, what he has only wished, what still needs his yes.
4. **Route it** with the table below. Each route names its template, what it writes, its base, its hold, its red-then-green check, its sheet to Luke and its card.
5. **Validate.** `python3 -I scripts/intake_check.py records/<id>.md`. Nothing leaves the desk until it prints PASS.
6. **Fill the templates** (`templates/T1` to `T11`) from the record, one a route, and hand them to the front desk as cards. A look route also fills T11: 2 or 3 rough versions, Luke picks, only the winner is finished (V401). `python3 -I scripts/versions_check.py <the card>` must print GREEN before a look card is filed.
7. **Reply to Luke** in three plain lines: what I saw, what I will do by default, what I need. Add a shot ask to the shot list when the media is too soft or has no scale, and run `zsh B/tools/shotlist_check.zsh`.
8. **Retro.** One row in `METRICS.csv`, one block in `LESSONS.md`.

### The record

Front matter, then a table with one row for each photo or each stretch of a video. `records/FI-20261219-01.md` is the worked example and the routing golden case.

```
---
id: FI-YYYYMMDD-nn
received: <when, how, which rows>
files:
  - path: B/refs/luke-<name>/<file>
    sha256: <all 64 characters>
    bytes: <n>
    kind: <video or photo, size, length>
    captured: <when, or "unknown (the tag is the upload time)">
    gps: <from the file, or "none in this copy">
    copy: <original, or chat copy>
    handling: untouched (...)          <- must start "untouched"
    in_library: <LIB/... or no>
luke_words:
  - V<row> <time>: "<his words>"       <- or (no words)
place: <a fact with its source, or GUESS ... Check: ...>
purpose:
  look_target: <said, V<row> | front desk reading [p] | not said>
  texture_source: <said ... | wished ... | not said; needs his yes>
consent:
  texture_source: needs his yes        <- or: said, V<row>: "his words"
  art_edit: needs his yes              <- or: said, V<row>: "his words"
  fixed: his file is never moved, edited or compressed; ...
maps_to: <which forest, which pictures>
routes:
  - name: <plain name>
    to: <skill>
    template: <T1 to T10>
    kind: <look | texture | shot_ask>
    writes: <pictures only, ... | board text only | maps folder only | what it saves>
    base: <...>   hold: <...>   check: red-then-green. Red ... Green ...   sheet: <...>   card: <...>
open_questions: <each with its Default>
after: <filled at the end: what Luke corrected, the match numbers, his verdict in his words>
---
| Seconds | Subject | Surface | Species | Light | Angle | Scale cue | Blur | Usable as |
```

- A consent line counts as his yes only in this form: `said, V<row>: "his words"`.
- `writes` is the one line that says what a route leaves behind. Anything other than pictures, board text or a folder of maps counts as saving game art.
- A species cell reads "not named", "<name> (to confirm)", or carries Luke's quote with its row, or `source: <where>`.
- A texture route says `source_region` and `target_region`. When they differ, the route also carries the row of Luke's that allows the two, word for word: `region_allowed_by: V409: "The texture files can be used both for Norway and Oregon because the ecotype is the same."`

### What the validator refuses (frozen; the improve loop cannot loosen it)

1. A texture route whose `consent.texture_source` is not "said", with his quote and its row.
2. A species name with no quote from Luke and no source.
3. A texture route from one species onto another, unless a row of Luke's allows it by name (V306 is such a row, for bark, "for now").
4. A texture route from one region into a forest of another, unless his yes names both, or a row of Luke's allows the two regions by name and his yes names the forest (V409 is such a row, for Norway and Oregon). A GUESS place counts as another region; only his yes naming both clears it.
5. Any edibility, toxicity, taste or medicine word.
6. A file with no full sha256, a file whose sha256 no longer matches, or a record that says his file was moved, edited or compressed.
7. A route with no base, no hold, no red-then-green check or no sheet-to-Luke step.
8. A route that changes or saves a picture of the game's, or names a delivery folder, while `consent.art_edit` is not "said" with his quote and its row. A pictures-only route passes.

`python3 -I scripts/intake_check.py --selftest` runs 19 cases: the real record must pass, three controls with his yes must pass, and fifteen bad copies must each be refused with the right number.

### The router

| What he sent and what it is for | Goes to | Template |
|---|---|---|
| A texture for a baked forest (with his yes) | the road (part 4), which calls local-materials and the repack recipe | T2, T3 |
| How things meet the ground; shade | ground-shadows | T4 |
| Floor cover, logs, stumps, ferns, moss on trunks, lichen, rocks, fog, layout | forest-dressing | T1 |
| How bright, how coloured or how dark a surface is under forest light; "does this picture match the game" | forest-light | T10 |
| A mushroom Luke has named | fungi-species-profile, then fungi-mushroom-builder (surface only, that species only) | T5, T6 |
| A marked-up screenshot, "this looks wrong" | folded into the open card that owns it; if none, fungi-bug-hunt | T7 |
| A look target | the blind side-by-side judges first (T9); realism logged only, with its agreement number beside it (T8); a winner re-checked by a fresh critic against TODAY | T9, T8 |
| Any look round: a route that makes a new look to show him | the same skill as its row above says, as 2 or 3 rough versions; he picks; only the winner is finished | that row's template, with T11 on top |
| Media too soft, or no scale | a shot ask on the shot list | (the reply) |

Every template has the same five lines in the same order: INPUTS, BASE, HELD, CHECKS, PICTURE TO LUKE. Luke-only in every template: his yes in words before any picture of the game's is changed or saved; the go before any look joins the game line; anything on his phone; taking new photos; naming a species; his field words; any deletion or compression.

### The reply to Luke

Three plain lines after every intake: what I saw, what I will do by default, what I need. Each record ends with its own.

## 4. The road: photo -> phone forest texture

The whole road, its 14 steps and its 15 checks, is `references/photo-to-forest.md`. How the game draws the floor is `references/how-the-floor-is-drawn.md`. What makes a photo usable is `references/shooting-for-textures.md`.

**What v0 can do on the road today: measure.**

1. Pick two or more of his sharpest frames (`frame_survey.py`) and one game still at the same kind of view.
2. Mark the same named patches on each in a `patches.json`: moss on the log, moss beside it, litter, wood, the crease strip, the floor 50 to 100 cm out.
3. `python3 -I scripts/photo_match.py patches.json --out DIR` draws `patch-sheet.jpg` and stops. **Look at the sheet.** Hand-placed boxes miss: the first try on IMG_2217 hit a seedling and the log's cut end, and today's boxes took two rounds.
4. Run it again with `--looked <the code it printed>`. It prints, for each patch: lightness, saturation and hue in the game and in his frame, the colour distance, and MATCHED or NOT MATCHED. Then the ratios inside each picture: moss against litter brightness, the crease ratio, the green share.
5. `python3 -I scripts/side_by_side.py` makes the sheet: his frame | game today | game after.

**Pass marks** [p]: colour distance 10 or less on each patch; saturation within 0.05; hue within 10 degrees; moss against litter brightness within 0.10 of the photo's. The crease ratio is reported only: its pass mark belongs to ground-shadows.

**How to read the numbers**
- A phone photo and a game still do not share an exposure. Lightness alone proves little. Saturation, hue and the ratios inside one picture are the sturdier numbers.
- One frame is not a target. His two frames of IMG_2217 disagree on moss against litter brightness (0.90 and 1.46). Use several frames.
- The crease ratio from a still is not the ground-shadows contact number. The game's number of record is ground-shadows'.

**Everything after measuring** (the colour move, the look stills drawn in memory, the blind three-up judge, the save step on his yes) is not made yet. Until his yes in words to the art edit, the road makes pictures only.

## 5. Golden cases

- **Routing: `records/FI-20261219-01.md`** (IMG_2217). The validator must pass it, must refuse a copy with a texture route and no yes, and must refuse a copy whose round A saves a game picture while `art_edit` still needs his yes. Evidence: `golden/routing/selftest-red.txt` (before the refusals were written: both bad copies passed) and `golden/routing/selftest-green.txt`.
- **Match: `golden/IMG_2217/`**. The frozen inputs (two frames, the game still `B/sheets/W1059/after-ng-view2-turn3.png`, `patches.json`) and today's numbers (`match.txt`): all six patches NOT MATCHED against both frames. This is the "before". Round A's stills and numbers are added by W1073.
- **Texture:** the pilot's frozen input, its recipe and its saved file's sha256, added when W1073 and W1079 deliver.

## 6. Improve

It follows `NW/.claude/skills/SELF-IMPROVE.md` (retro, promote, prove, commit, prune), made stricter the way fable-game-plan step 5 is.

- **METRICS.csv:** one row an intake, rows only ever added.
- **LESSONS.md:** one dated block a run, Luke's corrections word for word (`Luke:`).
- **At most one edit a run**, aimed at the worst number or at a correction of Luke's (that wins). Logged as `trial` in CHANGELOG.md with the old and the new text. Kept only if the next run's aimed number is no worse and the cost is within 25 %. Every 5th run prunes only.

**Never changed by the improve loop** (Luke's OK needed, in his words): the rules lines; the pass marks; the critic's prompt and what it is shown; `check.zsh`; the validator's eight refusals; the caps; the locked files; past rows of METRICS.csv. `FROZEN.sha256` will hold their fingerprints.

**The lock.** `zsh check.zsh` holds these to their fingerprints in `FROZEN.sha256` (made Sun 20 Dec 2026, V407 upgrade 10). Only `zsh check.zsh --refreeze <row> "<Luke's words>"` records them again, by the session he said it to, never by the improve loop; every refreeze is a line in `CHANGELOG.md`. A skill must never make its own exam easier. What it holds: the rules lines (part 2); the eight refusals and the self-test line; the pass-marks line; the line above; `intake_check.py`, `versions_check.py` and `photo_match.py` (each carries its own self-test); the golden files; the routing golden record without its `after:` lines; T11's worked example; what a critic is shown and asked (the INPUTS lines of T8 and T9, the blind-critic paragraph of the road); the rows `METRICS.csv` held on the day of the freeze; `check.zsh` itself.

## 7. Tools on this MacBook

- Run the scripts as `python3 -I`. They need PIL only. numpy sits in the user folder here and `-I` does not see it.
- `ffmpeg` and `ffprobe` are at `/opt/homebrew/bin`. `frame_survey.py` reads the video through them and never changes it.
- One script at a time, niced. Measured peaks on Sat 19 Dec: `frame_survey.py` 215 MB (a 1,080-line video), `photo_match.py` 114 MB, `side_by_side.py` 72 MB, `intake_check.py` 23 MB.

## 8. Placeholders

Every [p]: the name `field-intake`, its branch, the script names, the record id form, the field name `art_edit`; the pass marks (colour distance 10, saturation 0.05, hue 10 degrees, brightness ratio 0.10); the moss-green rule in `photo_match.py` (hue 50 to 170 degrees, saturation 0.15 or more); the self-test tolerances (0.5 colour distance, 5 %); "soft" under half the game's rate; the median of three frames for a ratio target; the library folder name `2026-12-19-chat`.
