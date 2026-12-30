# The road: photo -> phone forest texture

Source: `B/plans/PLAN-field-intake-1219.md` part 4, copied word for word on Sat 19 Dec 2026 (W1070). Notes added by W1070 are at the end and marked. Step 4 was split into 4a, 4b and 4c by W1143 on Sun 20 Dec 2026; its old line is quoted in W1143's notes at the end.

Short names: **B** = `Mushroom-Game/handoff/foliage/board` · **G** = `Mushroom-Game` · **NW** = `G/night-run/wt/newgrowth-wood` (branch `ls/newgrowth-wood`) · **LIB** = `~/YOUR-FOLDER/Field-Photos` (Luke's field library) · **SH** = `B/plans/PLAN-shadow-skill-1219.md`. "verified" = the plan run opened the file or measured it on Sat 19 Dec 2026. "GUESS" = not settled; the step that checks it is named. [p] = a placeholder until Luke or a measurement fixes it.

Every number in this part is [p].

**The job loop (every job, in order)**
1. **Freeze.** Record his file's sha256. Copy it into LIB under a dated folder and add its lines to LIB's README (add only; nothing of his is moved, edited or compressed). Copy the input forest file to the job's own folder with its sha256. Never work on the game's copy.
2. **Survey.** Photos: mark usable patches. Videos: `frame_survey.py` picks the sharpest frames. Print the true source sharpness in px per metre, or "no scale" when there is no cue.
3. **Scale** from cues (a needle, a cone, a coin, a hand), with an error range. Marked "estimate" with no cue.
4. **Cut** (texture jobs only, and only on his yes naming the source, V268). Three parts, in this order, all before any render (split by W1143, 20 Dec; the old one-line step is quoted in the notes at the end):
   - **4a. Crop** at full size.
   - **4b. Remove the photo's own shadows.** Its own step, with its own check (`capture-facts.md` fact 7). The step takes the photo's own light and shade out of the crop, so the tile carries pattern and the game's light picture carries the light. **Check:** one number that says how much of the photo's own shadow is left in the crop, before and after. Red: the raw crop. Green: at or under the pass mark. The number, its tool and its pass mark come from W1158 [p]; until W1158 delivers, this step is not made (`tile_cut.py` is not made either, W1074).
   - **4c. Tile** with the continuation blend (never mirrored), check a 2 x 2 repeat, make a contact sheet. The tile leaves as pattern only, at the old tile's average brightness.
5. **Colour.** The photo's own colour is the target for the same surface and species only. It is set in the light picture, by measuring our still against his photo at the same framing, with the gain pinned (forest-dressing lessons r2, r3). Numbers that cancel the camera's exposure come first: saturation, hue, and ratios inside one picture.
6. **Look stills, nothing saved.** Blender phone-look stills at the game's own places and turns, before and after. The "after" is drawn in memory only: the still tool loads the forest's pictures, `floor_tone` changes the loaded light picture's dots inside Blender's memory just before the picture is drawn, and the changed dots are gone when Blender closes. No picture of the game's is written, no forest file is repacked, no delivery folder is made. What is kept: the stills, and the recipe as a small text file (the wood pieces, reach, strengths, target colours), so the same change can be made again exactly.
7. **Measure** against his photo (the checks below).
8. **Blind accuracy critic.**
9. **Sheet** to Luke, plain words first. It says the pictures changed no game file, and asks for his pick and his yes to changing the picture.
10. **Save, only on his yes in words.** The recipe is run again on the picture as the save tool reads it. Same picture name, size and format, inside the frozen copy of the forest file. Light pictures that are JPEG: only the 16-dot blocks under the change are re-made, at the picture's own quality tables (the ground-shadows save step, proven first on a scratch copy); every other block keeps its stored numbers. Repack so only the named pictures differ. "Off" gives the input byte for byte. A recipe, never a whole changed picture, is what passes from the look stage to the save stage.
11. **Saved against picked.** Stills drawn again from the saved file must match the stills he said yes to. If they do not, he gets a new sheet before anything else happens.
12. **Hold.** A delivery folder with SHA256SUMS.
13. **Join** only on his go. The Simulator shot at the same pose comes at the join (V290), every launch `-silent -soundOff`.
14. **Retro.** LESSONS.md, METRICS.csv.

**The checks every job runs**
| # | Check | Pass |
|---|---|---|
| 1 | **Source sharpness**: px per metre of his photo against the game's rate at that surface (new growth today: moss 4,096 px per metre, litter 1,024). | Printed. Under half the game's rate: flagged "soft, upscaled N times" on the sheet. A whole 720-px-wide video frame would have to show no more than 18 cm of ground to match the moss tile, or 70 cm to match the litter tile. |
| 2 | **Colour distance**, a patch's average colour in his photo against the same-named patch in the game still (moss, litter, wood, the crease). | After: 10 or less on each, and none worse than before. Today, rough: moss 22, litter 16. |
| 3 | **Saturation gap and hue gap** (as W106 and W109g measured, blender-to-phone lines 277, 279). | Saturation within 0.05; hue within 10 degrees. Today, rough: saturation 0.40 against 0.16. |
| 4 | **Moss against litter brightness** inside one picture. | The game's ratio within 0.10 of the photo's. |
| 5 | **Crease ratio**: the ground-shadows contact number, measured on his photo as the target (marked strips), and on the game. | Reported here. Its pass mark belongs to ground-shadows; this road never sets a second one. |
| 6 | **Moss share** in the half metre beside the wood. | Reported; within 15 points of the photo for a cover job. |
| 7 | **Tile repeat visibility** in a still. | Not worse than before. |
| 8 | **Nothing else moved.** Dots changed outside reach. | Look stage (in memory): 0, counted on the dots before and after the rule. Saved file: PNG 0; JPEG 0 beyond one 16-dot block of a patched block. |
| 9 | **Parity.** Look stage: the job's copy of the forest file still has the input's sha256 after the stills, and the job folder holds no changed picture of the game's. Saved file: every mesh the same; only the named pictures differ; off = the input. | Look stage: sha256 equal; a file list of the job folder. Saved file: `same_usd.py` green; sha256 equal for off. |
| 10 | **Caps**, stated with numbers. New growth: 1,488,000 triangles with 0 spare, so no new shapes; 577.1 MB. Old growth art caps: 1,488,000 and 553.5 MB. Game tests: 1.5 M and 600 MB. | Unchanged (same picture sizes, no new shapes). |
| 11 | **No black.** Black share of each changed picture. | Not higher than before. |
| 12 | **Seam** where the inner floor meets the middle floor. | Same colour both sides within 1 level. |
| 13 | **Locked files** and **his file**: sha256 before and after. | Unchanged. |
| 14 | **Join only:** the game picture equals the Blender picture by number (BP:57); Stands.sha256; the places judge and its fingerprint; forest read test on both loading paths; the W1060 list. | All green. |
| 15 | **Saved against picked** (saved file only): each named patch in a still drawn from the saved file against the same patch in the still Luke picked. | Colour distance 2 or less on each. Over it: a new sheet to Luke. |

- Look stage, before his yes (steps 6 to 9): checks 1 to 7, 10 and 13; checks 8, 11 and 12 counted on the dots in memory; check 9 in its look-stage form. Saved file, after his yes (steps 10 to 12): checks 8 to 13 and 15. Join: 14.

**Blind accuracy critic.** `closer_judge.py`: his photo in the middle, before and after on the two sides in random order, no labels: "Which side is closer to the middle picture in colour and in how the wood meets the ground? Left, right or cannot tell." Three pairs, one fresh judge a prompt. Pass: "after" wins 2 of 3 pairs, each with more than half the judges. Realism (T8) is logged only.

**One picture, two jobs.** This road and ground-shadows both change `ground_core_lm.jpg` in new growth. Rule: both start from the same frozen input; `floor_tone.py` takes the shade factor as an input (at the look stage it is multiplied in memory, like the colour); one saved picture carries both. Never two saves of that picture one after the other.

**Two Macs.** Text, records and the picture-only tools: MacBook, niced, one script at a time, no seat. Anything that opens a forest file, makes Blender stills or uses the Simulator: MacBook, under its seat. The mini is not used: it has no copy of LIB (forest-dressing SKILL.md line 20: "The mini has no copy") and allows no downloads.

**What it reuses (signature read today unless marked)**
- `repack_usdz.py` (NW `Art/maps/oregon/stands/w1059/`): `in.usdz out.usdz [arcname=newfile ...]`. Reusable as it is. A picture is named by its path inside the forest file, which holds its pictures under `0/` (listed today with `unzip -l`): `0/ground_core_lm.jpg=<new file>`.
- `same_usd.py` and `gold_view.py`: present at commit f5591b755 (checked with `git cat-file`). `same_usd.py <patch A> <patch B>` takes two unzipped forest folders. Signatures as SH part 4 read them. GUESS that `gold_view.py` runs on new growth (SH's own GUESS). Check: the pilot's first still, held against the Simulator still.
- **How the still tool reads pictures (verified, read at f5591b755).** `gold_view.py` (47 lines) runs the source of `tools_gold/kit_w105/closeup_find1.py` with extra lines put in just before the line that draws the picture; its `--ids` look is added that way (lines 18 to 45). In `closeup_find1.py`: `load_usdz` (line 255) unzips the forest file into the tool's own temp folder (line 97); `img` (200) loads each picture with `bpy.data.images.load` (202) and reads a light picture as raw numbers (204); the picture is drawn at line 376; the temp folder is removed at 377. So `look_still.py` can put a look on the loaded light picture at the same point, in memory, and nothing of it is left on disk. GUESS that Blender draws dots changed in memory on a picture it loaded from a file. Check: W1073's control still (a flat-coloured square set in memory must show at its spot). If it does not show, the changed dots go into a new picture made in memory (`bpy.data.images.new`) wired in place of the loaded one; still nothing is saved.
- `contact_number.py`, `forest_dump.py` (ground-shadows draft): they exist, and `B/RESULT-W1062.md` reports new growth measured. I did not run them. GUESS that they are memory-safe on new growth (the blow-up was on old growth). Check: W1073 runs them under a memory watch.
- `shade_apply.py` (ground-shadows draft, 226 lines; read today, not run): `save <old picture> <new dots: .png or .npy, the whole picture> <out picture> [--json F]` and `prove <a JPEG light picture> <scratch folder> [--json F]` (lines 17-18). `prove` works on its own scratch copy, darkens a made-up stripe, saves it with the block patch, counts every dot that moved, makes the "off" copy, and also makes a plain whole-picture re-save for comparison (function `prove`, line 168). It prints `SAVE PROOF PASS`, or `SAVE PROOF FAIL` with exit 1 (lines 218-222). It has never been run (`B/RESULT-W1062.md` lines 41, 62, 135). W1080 runs it.
- New growth's floor light picture, as the save step will meet it (read from NW's forest file today): `0/ground_core_lm.jpg`, sha256 b65b53227e17..., 4096 x 4096, colour stored at half size both ways (so 16 x 16-dot blocks), not progressive. `0/cards_lm.png`: 4096 x 4096, 8-bit colour, a PNG (saved without loss).
- `jpegtran`, `ffmpeg`, `ffprobe`: on the MacBook (`/opt/homebrew/bin`). Three Pythons, checked today: `python3` on the path is `/opt/homebrew/bin/python3` (3.14.5) with numpy and PIL, no `pxr`; Blender's own Python has numpy and `pxr`, no PIL; `/usr/bin/python3` has numpy, no PIL. So `shade_apply.py` (numpy and PIL) runs under the Homebrew one, the still tool under Blender's, and `floor_tone.py` uses numpy only so both can run it.
- Not reusable as it is: `pair_judge.py` for the "closer to the photo" question (fixed question).

---

## Added by W1070 (Sat 19 Dec 2026)

**What exists in v0.** Steps 1 and 2 of the job loop (freeze, survey), check 2, 3, 4, the stills form of 5 and 6, and the sheet: `frame_survey.py`, `photo_match.py`, `side_by_side.py`. Not made yet: `floor_tone.py`, `look_still.py` (W1073), `tile_cut.py`, `repeat_check.py` (W1074), `closer_judge.py` (W1073), the save step (W1079, after W1080).

**Corrections to the lines above, found while building v0**
1. **`python3 -I` cannot see numpy on this MacBook.** numpy sits in the user folder (`your Python folder/...`), and `-I` leaves that folder out. PIL is in Homebrew's own folder and is seen. So the three picture tools of v0 use PIL only. `floor_tone.py` is planned as "numpy only": it will run under Blender's Python (which has numpy), and under the Homebrew Python only without `-I`. W1073 must pick one and say so on its card.
2. **Check 5 has two forms that are not the same number.** `photo_match.py` reads a crease ratio from two boxes in a picture (crease strip / floor further out). ground-shadows reads the contact and crease numbers from the forest's own data. On the leaning log today the still gives 0.80 and ground-shadows gives 1.29 and 1.21, because in the still the "floor further out" box lies on litter beyond the moss apron. The still form is for his photo (the target) and for a rough look; the game's number of record is ground-shadows'.
3. **His two frames disagree with each other on check 4** (moss against litter brightness 0.90 and 1.46). One frame is not a target for that number. Use the median of at least three frames [p], or leave check 4 as "reported" until the original file arrives.
4. **The patch sheet is enforced, not only advised.** `photo_match.py` prints no number until it is given the code printed with the sheet; the code changes when a box or a picture changes.

---

## Added by W1143 (Sun 20 Dec 2026)

1. **Step 4 is split into 4a, 4b and 4c.** The plan's line, word for word as W1070 copied it: "4. **Cut** (texture jobs only, and only on his yes naming the source, V268): crop at full size, flatten baked light, tile with the continuation blend (never mirrored), check a 2 x 2 repeat, make a contact sheet. All before any render. The tile leaves as pattern only, at the old tile's average brightness." "Flatten baked light", said in passing, is now step 4b with a check. The road still has 14 steps.
2. **The shadow check is not in the table of 15 checks yet.** It joins the table as check 16 when W1158 [p] delivers its number, tool and pass mark; `SKILL.md` part 4 ("15 checks") changes with it then.
3. **Regions (V409, 20 Dec).** Luke: "The texture files can be used both for Norway and Oregon because the ecotype is the same." A texture job from one of the two regions into a forest of the other is allowed when the record carries that row and his yes names the forest (the validator's refusal 4). His yes for that file and that forest (V268) and "one species only for that species" are unchanged.
4. **Several versions (V401).** A look round on this road (steps 6 to 9) makes 2 or 3 rough versions; Luke picks; only the winner goes on to step 10. The form is `templates/T11-versions-round.md`.
