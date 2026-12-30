---
name: ground-shadows
description: "Make wood, trunks, rocks and plants sit ON the forest floor in Fungi Forage's baked forests: measure whether an object reads as grounded in what the screen draws (contact, crease, shade and gap numbers), work out a contact shade from the shapes, paint it into the floor's light picture without touching any other dot, and prove it with before/after stills. Use for anything that looks like it floats, glows at its base or lies on top of the ground. Not for sun shadows, canopy light, films, or the moving mushroom's own shade disc."
---

# ground-shadows

Version 0.1 (draft on the board), Sat 19 Dec 2026, W1062 then W1064 (first job, pictures only). Made for V327. Not yet in the game repo (W1069 moves it to `.claude/skills/ground-shadows/` on branch `ls/skill-ground-shadows` [p]).
Source: `B/plans/PLAN-shadow-skill-1219.md`. `B` = `Mushroom-Game/handoff/foliage/board`.
**What works in v0.1:** the list step (`forest_dump.py`), the measuring step (`contact_number.py`), the mask (`shade_mask.py`), the three strengths with dither and their numbers (`shade_apply.py numbers`), stills with the shade held only in Blender's memory (`shade_stills.py`), the pictures-only parity check (`shade_parity.zsh pictures`), the sheet (`shadow_sheet.py`), the save step's proof on a scratch picture (`shade_apply.py prove`). the save into a forest file (`shade_apply.py apply`, then the W1059 repack), and the saved-file checks (`shade_parity.zsh file` and `stills`): first run on a real job by W1064 after Luke's yes to medium (V347). **Made Sun 20 Dec 2026:** `check.zsh` and `FROZEN.sha256` (the tamper lock, part 11).

Every number marked [p] is a placeholder: a first guess that Luke's pick or a measured job replaces. They are all listed at the end.

## 1. When to use

- Use it for anything that meets the forest floor and looks like it floats, glows at its base or lies on top: logs, sticks, stumps, trunk feet and root flares, rocks, plants.
- Mushrooms: only their baked home litter. The moving mushroom keeps its own run-time shade disc (`ForestSeat.shade`).
- Do not use it for: sun shadows, canopy light, films (use blender-render), the yard and the lab.

## 2. Rules (quoted)

- **V327** (Luke, 19 Dec): "That stick needs better shadows on the ground, do we have a specialized shadow skill that's honed in on our game and art style and workflows? If not use a fable agent to plan one because I think that's a piece of puzzle that we can optimize".
- **V331** (19 Dec): Luke's own video IMG_2217 is the look target for how logs meet the ground. "shaping/judging reference only; not a texture source without his yes". See `references/look-target.md`.
- **V194 / V320**: "each new look goes to him as pictures; joins the game only on his go". Pictures before any look joins.
- **V257** (as the plan quotes the front desk's note): "The floating logs the critic named stay as they are unless he says otherwise". V327 is him saying otherwise for **shade on the ground only**. Lowering logs and piling litter stay held.
- **V268**: trunk feet and roots are their own work (W1061). This skill shades them; it does not reshape them.
- **V44**: "No live lighting, no other render path". Every shadow is painted beforehand.
- Caps: old growth 1,488,000 triangles and 553.5 MB of pictures; new growth has 0 spare triangles. A shade job adds no shape and no picture.
- Locked files never change (`Baked.usda` and the pick files).
- Art is never compressed again. A changed picture may differ only where the shade is.
- No downloads. One heavy job a Mac (take the seat). Every launch `-silent -soundOff`. Never Luke's phone.
- One process at a time. Before each heavy step read `df -h /` and `sysctl vm.swapusage`. Stop under 50 GB free, or if swap grows by over 4 GB.

## 3. How shadows reach the screen

- The game draws the forest unlit: **colour x light^2.2 x gain**, plus fog. Nothing is lit or shaded while it runs.
- So a contact shadow is a soft dark band in the floor's **light picture**. It costs the phone nothing.
- Which picture holds what differs by floor. On the **inner floor** the light picture also holds the floor's colour, the moss and the maker's own contact darkening; the colour picture is a small repeating tile. On the **middle and far floor** the colour picture holds them.
- That is why the contact number is measured on what is drawn, not on either picture alone.
- Detail and the file and line numbers: `references/how-shadows-reach-the-screen.md`.

## 4. The menu

- **A, the default:** shade painted into the floor's light picture, worked out from the shapes, made from the shipped forest file. 0 triangles, 0 memory, no code.
- B (a stronger contact node in a full re-bake): old growth only, later, only if A reads as a stain.
- C (lower the log into the floor) and D (litter and moss piled against it): held under V257. Luke's word only.
- E (dark see-through cards): only for things that move. F (vertex colour) and G (shadows while the game runs): ruled out.
- Reasons, costs and risks: `references/technique-menu.md`.

## 5. The four numbers

`contact_number.py` prints them for every log, stump and chunk 40 cm or longer [p] with any corner within 9 m [p] of a camera place.

| Number | What it is | Today (19 Dec) | Luke's video |
|---|---|---|---|
| **Contact number** | What the screen draws on the floor 2 to 20 cm beside the wood, divided by the floor 50 to 100 cm out [p]. Drawn = colour x light^2.2, read at the light picture's dots. 1.00 = no darkening. Over 1 = brighter beside the wood. | Leaning log 1.29. New growth median 1.24. Old growth 1.13. Third forest 0.96. | About 0.9 to 1.1 |
| **Crease number** | The same for the first 6 cm beside the wood [p]: the meeting line itself. | Leaning log 1.21. Medians 1.17, 1.10, 0.88. | About 0.55 (darkest 4 cm: 0.45) |
| **Shade number** | The contact number's two strips, from the light picture alone. | Leaning log 1.21. Medians 1.17, 1.14, 0.95. | n/a |
| **Gap number** | Underside of the wood over the floor, in equal slices about 25 cm long [p]. Minus = sunk in. | Leaning log: sunk 3 to 17 cm, no slice in the air. | Every log sunk |

- **Where the strips start (front desk, Sat 19 Dec 12:00): the meeting line counts.** The crease and wide-strip numbers are measured out from the line where the wood's surface crosses the floor (`crease_meet`, `contact_meet`): that is what the camera sees. W1062's way measured out from the wood's outline seen from above; a stump's outline is its buried flare, up to 20 cm outside the line the eye sees, so that way misses stump creases altogether. The old numbers stay as a side column.
- **Marks (front desk, W1064) [p]:** green = crease number 0.70 or less at the medium strength, and wide strip 0.95 to 1.10. The older mark below is kept for the side column only.
- Old pass mark for "grounded": contact number 0.85 or less [p]. **Set aside**: Luke's own real logs read about 0.9 to 1.1 on the wide strip and are dark only in the crease. See `references/look-target.md`, "What the numbers should reach".
- A standing trunk is not in `contact_number.py`'s list (it lists fallen wood and stumps). `shade_apply.py numbers` gives a chosen trunk its crease and wide-strip numbers from the meeting line.
- A fifth number belongs to a shade job, not to a forest: the **shade factor** = floor light after / before, at the same dots. It cancels floor colour, so it is the true strength of the shade that was painted. (The plan called this the "shade number"; the front desk gave that name to the light-only ratio above.)
- An object that stays over the pass mark after shading is listed as **moss glow**, not failed: its moss, not its shade, is the cause.
- Gap flag: over 3 cm on over 5 % of the slices [p]. Shade will not fully ground a flagged object.

## 6. The job loop (every job, in order)

1. **Freeze.** Copy the input forest file to the job's own folder; record its sha256. Never work on the game's copy.
2. **List.** `python3 scripts/forest_dump.py <forest folder> <job folder>/dump`. Then `contact_number.py` joins the `logs` mesh into pieces, keeps those 40 cm or longer [p] (chips are left out) and prints them with place and bearing.
3. **Measure today (red).** `OMP_NUM_THREADS=1 nice -n 15 python3 scripts/contact_number.py <job folder>/dump --json before.json --md before.md`.
4. **Mask.** `OMP_NUM_THREADS=1 nice -n 15 python3 scripts/shade_mask.py <dump> <job folder>/mask --wood 250 289-291 ... [--trunk bark_PSME:2153]`. For each floor dot near a chosen piece: the **blocked share** = the share of the sky above it that the chosen wood blocks, counting only wood close by. Wood within 5 cm of the dot counts in full; its weight falls to nothing at 15 cm [p]. So the shade is a crease, not a band, and it cannot reach further than 15 cm whatever the strength. The wood is turned into 5 mm columns and 96 rays a dot are walked through them; no other shape is asked. Dots are placed through the floor's own light coordinates `st1`, never by assumed position. Leaf cards lying flat on shaded floor get the factor of the floor under them (card dots shared with another card are left alone). About 7 s, peak about 1.1 GB. `--selftest` proves it on a made-up wall.
5. **Apply.** Light factor = (1 - blocked share) raised to a power: soft 1.3, medium 2.5, strong 4.0 [p]. Never asked below 0.45 [p]. The stored dot = old dot x factor^(1/2.2), dithered by a fixed pattern (the same dot always gets the same nudge, so two runs agree), never brighter than before, never a new black dot. `python3 scripts/shade_apply.py numbers <dump> <mask folder> --json numbers.json` works all three strengths out in memory and prints each object's crease and wide-strip numbers with the checks; it writes no picture.
6. **Save without loss** (only after Luke's go). `shade_apply.py apply <forest file> <mask folder> <strength> <out folder>` takes the masked light pictures out, shades them, saves each and checks what was saved; it prints the `name=file` list for the repack. PNG: saved as dots. JPEG: only the 16-dot blocks under the shade are made again and dropped in with `jpegtran -drop`; every other block keeps its stored numbers. A PNG keeps its colour notes byte for byte. No change at all gives the input byte for byte. Then repack with the W1059 recipe (`repack_usdz.py`) so only the named pictures differ. Expect TWO pictures to change when leaf cards lie in the shade: the floor's light picture and the cards' light picture. In a JPEG, dots inside and right beside a re-made block move by 1 to 3 levels in either direction (W1064: 5,390 outside the shade, 4,417 brighter); say so, it is not a fault.
7. **Measure again (green)** and run the parity and cap checks. In a pictures-only job (the usual first pass, V334) steps 6 and 9 are skipped: `shade_apply.py numbers` is the green measure and `shade_parity.zsh pictures` is the parity check.
8. **Stills.** `shade_stills.py` under Blender, one run for every still: it loads the forest once through `gold_view.py`'s own code, lays each strength's dots into the two light pictures **in memory only**, draws that strength's stills, puts the pictures back, and writes `proof.json` (dots changed, 0 outside the mask, 0 differing from `shade_apply.py`, put back exactly). Before and each strength at the crew's place and turn, zoomed views of each kind of foot, one standing view a place, a mushroom close-up inside the shade, and one still with the chosen pieces painted flat colours to prove the right wood was shaded. The game's standing view is pitch -0.25, 60 degrees tall; the crew's Simulator shots are turned by hand, so match the turn by eye (W1064: 0.113 rad past the half turn). Time the first still; if it takes over 3 min [p], make fewer strengths at fewer views (W1064: 13 s the first, 3 to 9 s each after).
9. **Hold.** Only after Luke's go on the pictures: a delivery folder beside the game with SHA256SUMS. No game branch is touched.
10. **Sheet to Luke.** `shadow_sheet.py <stills> <out.jpg> --numbers numbers.json --refs ... --game view=<Simulator shot>`. Plain words first, the numbers table, today / soft / medium / strong side by side, a "where it got darker" picture, his video's frames beside the stills. Nothing joins without his go.
11. **Retro.** One line in `LESSONS.md`, one row in `METRICS.csv`, a line in `CHANGELOG.md` if a script changed.

## 7. The checks every job runs

| # | Check | Pass |
|---|---|---|
| 1 | **Crease number** from the meeting line (drawn value, first 6 cm [p]) | 0.70 or less at medium [p], or listed as moss glow |
| 2 | **Wide strip** from the meeting line (drawn value, 2 to 20 cm) | 0.95 to 1.10 [p], or listed as moss glow |
| 3 | **Old measure** (outline from above): contact and crease | Side column only |
| 4 | **Gap number** | Reported. Flag over 3 cm on over 5 % of the slices [p] |
| 5 | **Nothing else moved.** Dots changed outside the shade | In memory (pictures only): 0. Saved PNG: 0. Saved JPEG: 0 beyond one ring of 16-dot blocks round a patched block; stored numbers equal outside the patch box |
| 6 | **Parity.** Pictures only: the frozen input's sha256 unchanged, "off" changes 0 dots, the pictures are put back exactly, no light picture or forest file in the job's output folders. Saved file: every mesh the same; only the named pictures differ; "off" gives the input byte for byte | `shade_parity.zsh pictures` or `file` prints PARITY PASS |
| 7 | **Caps.** Triangles and picture memory | Unchanged, stated with numbers |
| 8 | **No stepped rings.** Largest step between neighbouring shaded dots **the eye can see** (dots hidden inside the wood are left out: the jump from hidden-dark to seen floor is not a ring) | No bigger than today's largest step there + 1 level [p] |
| 9 | **No black.** Share of black dots in each changed light picture | Not higher than before |
| 10 | **Litter and cards.** Floor-lying cards within 0.6 m [p] got the floor's factor | 0 pale cards on a shaded floor |
| 11 | **Seam.** Where the shade crosses from the inner floor picture to the middle one | Same factor both sides within 1 level |
| 12 | **Mushrooms by wood.** Close-up stills of mushroom places inside the shade | For Luke's eye and the critic |
| 13 | **Game-camera stills**, before and after | On the sheet |
| 14 | **Join only:** Stands.sha256, the places judge and its fingerprint, forest read test on both loading paths, 30 starts, frame rate and memory | All green |

**Blind critic.** Shuffled before/after pairs, no labels and no telling file names: "in which picture does the wood sit on the ground?" and "do you see a stain or a dark patch with no cause?". Pass [p]: the shaded picture is picked in 2 of 3 pairs and no stain is named. Realism is logged only. Count the pairs by kind of wood: in W1064 it picked the shade on both log pairs and could not tell at the stump and the thin trunk.

## 8. The scripts

| Script | Does | Notes |
|---|---|---|
| `scripts/forest_dump.py <forest> <out>` | Forest file to plain arrays: every mesh, both picture coordinates, each mesh's colour and light picture, the camera places; the floor's pictures copied out byte for byte | Needs the USD library, so it restarts itself under Blender's own Python. No Blender window. About 2 s a forest |
| `scripts/contact_number.py --selftest` | Proves the measure on made-up floors | A 0.70 band reads 0.70; no band reads 1.00; a band held in the colour picture is seen by the contact number and not by the shade number; a log lifted 25 cm reads 25 cm |
| `scripts/contact_number.py <forest or dump> [--json F] [--md F]` | The four numbers, one object at a time | 5 to 16 s a forest, peak memory about 750 MB. Stops itself over 2 GB (`--max-gb`). Prints its peak memory last |
| `scripts/shade_mask.py <dump> <out> --wood ... [--trunk ...]` / `--selftest` | The blocked share of every floor dot near the chosen wood, and of leaf cards lying on that floor | About 7 s, peak about 1.1 GB. Writes `mask.npz` and `mask.json` (not a game picture) |
| `scripts/shade_apply.py numbers <dump> <mask> [--json F]` | The three strengths in memory: crease and wide strip for each chosen object (meeting line, old measure in brackets) and checks 5, 8, 9 | About 9 s, peak about 950 MB. Writes no picture; two runs give the same file byte for byte |
| `scripts/shade_stills.py` (under Blender, see its top) | Every still of a job in one Blender run, shade held in memory only; `proof.json` | Reads `gold_view.py` and its kit from a scratch copy of commit f5591b755 |
| `scripts/shade_apply.py apply <forest file> <mask> <strength> <out>` | The save step on a real forest file, with its checks | 10 s, peak about 1.2 GB. Needs `jpegtran` |
| `scripts/shade_parity.zsh pictures ...` / `file ...` / `stills ...` | Checks 5 to 7; `stills` holds stills drawn from the saved file against the stills Luke saw | `file` runs `same_usd.py` under Blender's own Python; 3 s |
| `scripts/shadow_sheet.py <stills> <out.jpg> ...` | The sheet for Luke | Reads stills and notes only |
| `scripts/shade_apply.py prove <JPEG> <scratch>` | The save step's proof on a scratch copy | Expect: 0 dots moved beyond the one ring; "off" byte for byte |
| `scripts/shade_apply.py save <old> <new dots> <out>` | The save step | Needs `jpegtran` (libjpeg-turbo): MacBook only |

Read from elsewhere, not copied: `same_usd.py` and `gold_view.py` (commit f5591b755, `tools_gold/`, read with `git show`), `repack_usdz.py` (NW `Art/maps/oregon/stands/w1059/`).

## 9. Two Macs

- Numbers and the shaded file: MacBook only. `jpegtran` is on the MacBook, not on the mini, and the mini sits close to its disk line.
- Blender stills: whichever seat is free. Simulator shots and joins: MacBook only (one Simulator).

## 10. Golden case

- The new-growth leaning log, wood piece 250, from a frozen copy of the forest file of 19 Dec (`oregon_D1S2_patch.usdz`, sha256 6aeb44137d83..., 170,866,331 bytes).
- Expected today: contact 1.29, crease 1.21, shade 1.21, NOT GROUNDED, gap: sunk 3 to 17 cm, 0 % of slices in the air.
- Its neighbours: the stump, pieces 289-291 (contact 0.94, crease 1.00, shade 0.98).
- After numbers, the settings that gave them and how to run it again: `references/golden-case.md` (W1064). In short, from the meeting line: today crease 1.16 / wide 1.27; soft 0.70 / 1.15; medium 0.59 / 1.09; strong 0.55 / 1.05.

## 11. Improve, and what the improve loop never changes

- Follow the repo's `.claude/skills/SELF-IMPROVE.md` (retro, promote, prove, commit, prune).
- Never changed by the improve loop: the target numbers and gates (set from Luke's pick), the caps, the locked files, the picture-go rule, `check.zsh`, and `contact_number.py`'s pass marks and self-test.
- **The lock.** `zsh check.zsh` holds these to their fingerprints in `FROZEN.sha256` (made Sun 20 Dec 2026, V407 upgrade 10). Only `zsh check.zsh --refreeze <row> "<Luke's words>"` records them again, by the session he said it to, never by the improve loop; every refreeze is a line in `CHANGELOG.md`. A skill must never make its own exam easier. What it holds: the rules lines (part 2); the four numbers and their marks (part 5); the checks and the blind critic's pass (part 7); the golden case (part 10); the line above; `contact_number.py` (its pass marks and self-test); `references/golden-case.md`; `references/look-target.md`; the rows `METRICS.csv` held on the day of the freeze; `check.zsh` itself. Not locked: the other scripts, so the two W1067 hand workarounds can still be folded into the tools.

## Placeholders: every [p] in this skill

- The name `ground-shadows`, its later branch `ls/skill-ground-shadows`, every script name.
- **Reach 9 m**: an object is listed when any corner is within 9 m of a camera place.
- **Card band 0.6 m**: floor-lying leaf cards within 0.6 m of the wood are shaded with the floor. "Floor-lying" = flat within 30 degrees and centre within 10 cm of the floor (both [p]; the plan counted 957 near the leaning log by another rule, this rule counts 1,767).
- **Still limit 3 min**: a first still slower than this means fewer strengths at fewer views.
- Strips: near 2 to 20 cm, far 50 to 100 cm, crease 0 to 6 cm.
- Marks: crease 0.70 or less at medium, wide strip 0.95 to 1.10, both from the meeting line (front desk, W1064). Old pass mark (side column): contact number 0.85 or less.
- Large piece: 40 cm or longer. Same object: centres within 15 cm seen from above. Log: length 3 times its width or more.
- Gap: slices about 25 cm, 12 slices round a stump, flag over 3 cm on over 5 % of slices.
- Other wood: far-strip dots within 20 cm of other wood are left out; trunk bark counts within 50 cm of the floor.
- Fewest dots for a number: 200.
- Mask: wood counts in full within 5 cm and not at all beyond 15 cm; 96 rays a dot; 5 mm columns; the meeting line is where the wood crosses 4 mm above the floor; a trunk's lowest 60 cm is used. Strength powers soft 1.3, medium 2.5, strong 4.0. Never asked darker than 0.45 (rounding to whole levels takes a few of the darkest dots to about 0.40). Luke has not picked a strength yet.
- Stepped-ring check: today's largest step + 1 level. Critic pass: 2 of 3 pairs, no stain named.
- Memory guard: 2 GB.
