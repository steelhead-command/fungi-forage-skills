# What a Blender still must do to match the game (forest-light)

Written by W1124, Sat 19 Dec 2026, 23:40, from `B/plans/PLAN-light-skill-1219.md` part 2d. W1092's result added Sat 19 Dec 23:58.

> **Filled in, Sat 19 Dec 23:58, by the same run that wrote the page** (the front desk's word: "fill the marked line yourself"). `B/RESULT-W1092.md` landed at 23:55. The "Now" column and the W1092 proof below are **W1092's numbers, taken from its parts 1 to 6**; the tool itself is on the Mac mini's hub (branch `ls/still-tool-game-light` at 79bf37405, the line in `B/ART-TIP.md`), which this run may not touch, so they are not re-read here. What this run **measured itself** is marked so: the truth check on W1092's stored stills.

## In plain words

- A Blender picture that lights every piece in colour **lies** for bark, crowns and the third forest's logs. The game lights those in grey. (Old growth's logs were on this list until W1135, Sun 20 Dec 2026: the game lights them in colour now.)
- **Since W1092 (19 Dec, 23:55) the still tool is honest by default.** With no switch it lights each piece the way the game does, forest by forest, and it draws the game's own fog and sky.
- It has been held against the real game: old growth, moss rounds b and c, three views; new growth, two views. Every measured piece is within 1.6 levels of 255. One level cannot be seen.
- The old picture is one switch set away (`--all-colour --fog scene --sky flat`), so old and new can be laid side by side.
- **Still not proven:** the third forest (not drawn); mushrooms and the missing shade disc under them (a guess); the phone (every game picture is the Simulator's).
- **The MacBook's own copy of the tool is still the old one.** The honest tool is on the Mac mini and the hub only.
- One finding matters for art: **where the game lights in colour, the light's colour comes out stronger than its stored numbers.** That is a measured fit with a guessed cause (see below).

## The tool

- `Art/maps/oregon/stands/tools_gold/kit_w105/closeup_find1.py` (the find close-up), `tools_gold/gold_view.py` (the standing view) and `stand_load.py` (the loader other tools use). **Now:** branch `ls/still-tool-game-light` at 79bf37405, on the mini's hub; two files changed (`closeup_find1.py`, `gold_view.py`). Before: `--game-light` was a switch, on branch `ls/forest-roots-moss` at da7f750db.
- **Switches at 79bf37405 (W1092's table):** none, or `--game-light` = the game's rule, fog and sky. `--all-colour` = the old light. `--grey` = every light picture grey. `--fog scene` = the forest file's own fog and sky. `--fog "#c4ccd1,0.028,0"` = a trial fog (colour, thickness a metre, start in metres). `--sky game|scene|flat`. `--light-gamut srgb` = colour light by its stored numbers. `--game-channel r` = grey from the red channel (the wrong one, kept to compare). `--stand D1S2` = name the forest. `--all-colour --fog scene --sky flat` = **the whole old picture: 0 dots differ from the tool at f75483dbe.** Round c's `--game-cards 0|1` still works.
- A forest the tool's table does not name is treated like new growth (W1092: the game's own fall-back as it read it, not a tested case).
- **What follows is the older state, kept because W1124 read it line by line:**
- **verified by W1124:** the MacBook's own copy (`G/wt-art-gold-d1s1-mbp`, branch `ls/foliage-spread` at ad13cc19a) has no `--game-light` at all; it has only `--grey` (line 88).
- **verified by W1124 on the front desk's seed copy** `B/sheets/W1124/seed/closeup_da7.py` (the hub is on the Mac mini, which W1124 may not touch, so that this copy is da7f750db is the front desk's word):
  - the switches, line 96: `--game-light`, `--game-channel bw|r` with bw the default, `--game-cards` with 1 the default;
  - the name rule, lines 290 to 304: the same three names, the light picture found by name (line 296);
  - one channel through brightness, lines 236 to 240;
  - the power 2.2 and the gain, lines 249 to 252;
  - the cutout at 0.5, line 267;
  - fog taken from the scene file, lines 103 to 105 (the fall-back constant, line 42);
  - the sky is a flat world in the fog colour, lines 410 to 415;
  - Eevee, Standard view, look None, lines 416 to 424.
- `gold_view.py` reuses that source by string replace with two asserts (lines 8 and 19, verified on the MacBook copy) and keeps the source's own argument reader, so `--game-light` passes through to standing views (the plan's reading at da7f750db; not re-read by W1124).

## The twelve points

"Before" = the tool at da7f750db (W1124's reading). "Now" = the tool at 79bf37405 (`B/RESULT-W1092.md` part 6).

| # | The still must | Before (da7f750db) | Now (79bf37405, W1092) |
|---|---|---|---|
| 1 | Use the per-piece rule of `references/light-rule.md`, per forest | Done for old growth | **Done for all three** by table; proven for old and new growth; the third forest not drawn |
| 2 | Read the one channel as brightness | Done | Done; measured again: brightness 0.5 / 0.8 / 1.0 levels from the game (moss, bark above, floor ring), the red channel 4.5 / 9.6 / 1.0 |
| 3 | Light raw, to the power 2.2, times that forest's gain (18.97, 47.24, 19.58) | Done | Done, unchanged |
| 4 | Colour x light, no tone map, Standard view | Done | Done; **plus** colour light read as Display P3 numbers (a measured fit, cause a GUESS; `--light-gamut srgb` turns it off) |
| 5 | Cut out at 0.5 | Done | Done, unchanged |
| 6 | Use the game's fog: #A9B5A6, 0.025 a metre, from 8 m (`ForestWorld.swift` lines 433 to 435). The game has one fog for every forest and reads no forest file's own | Wrong for old growth: it took the scene file's #a3adb0, 0.034, from 15 m | **Fixed.** Far haze within 0.9 and 0.4 levels at view 2 turn 2 (the old tool 7.2 and 12.9) |
| 7 | Use the game's two-colour sky (#E6D2A8 at the horizon, #8EA6B8 overhead, lines 436 and 437) | Wrong: a flat world in the fog colour | **Fixed.** Within 0.9 and 0.8 levels, measured in new growth where the sky shows (127 and 871 dots; old tool 23.6 and 20.0). Old growth's views show 3 dots of sky: not measured there |
| 8 | Cards in colour in old growth and the third forest, grey in new growth | Wrong by default for new growth | **Fixed.** New growth's 8 card pieces grey, 0.2 to 0.4 levels off the game (old tool 2.0) |
| 9 | Mushrooms grey-lit; and say that the run-time shade disc under a mushroom (`ForestSeat.swift`, `shade`, line 184) is missing | No disc; not held against a Simulator close-up | Mushrooms grey-lit by rule; no disc. **Still a GUESS:** no Simulator close-up of a find in this forest is on the board |
| 10 | The game's camera: standing pitch -0.25, 60 degrees tall, 1206 x 2622 | Done | Done, unchanged |
| 11 | New growth with Floor colour off is all grey | `--grey` | `--grey` |
| 12 | Be proven against Simulator shots before it is trusted | Once, for old growth (W1086) | Old growth rounds b and c, three views; new growth, two views |

Points 6, 7 and 8 were W1092's reds. **All three are green now** (W1092's four marks, no range widened). Point 9 stays a guess.

## Proof

- Old growth, moss round b, three views (`B/RESULT-W1082.md` line 334): read as brightness the still is 1.1 / 1.3 / 1.5 / 1.2 levels from the Simulator (bark, bark higher, moss, floor). Read as red: 5.0 / 5.4 / 2.9 / 1.1. The old tool: 4.3 / 5.5 / 5.6 / 1.0.
- Old growth, moss round c (`B/RESULT-W1086.md` lines 6 and 21 to 31): 0.4 to 2.2 levels; green dots 44,939 in the game against 43,914 in Blender.
- The skill's own replay of both stored pairs: `references/golden-case.md` (written by W1125).
- **W1092 (`B/RESULT-W1092.md`, its numbers):**
  - Its four marks: green dots on Luke's trunk, round b, tool against game 30,597 / 31,553 = **0.97** (old tool 1.54); bark above the moss changed **2.4 %** (the game 2.3 %, old tool 9.5 %); far haze **0.9 and 0.4** levels; new growth's leaf cards grey, **0.2** levels off.
  - Old growth, rounds b and c, three views: green ratios 0.97, 0.98, 1.02, 1.00, 0.99, 1.02; boxes 0.3 to 2.3 levels.
  - Old growth piece by piece at view 2 turn 2 (12 pieces, weighted by dots): **0.84** levels (old tool 3.40).
  - New growth, two views, all pieces weighted: **1.11 and 1.16** (old tool 2.72 and 2.66). Its inner floor is still 1.5 to 1.6 darker in the tool, evenly: not explained.
- **Measured by this run with the skill's own truth check** on W1092's stored stills (`B/sheets/W1125/extra-w1092-stills.txt`): the honest tool's stills PASS in 3 of 3 views for round b (worst box 1.0, 1.7, 2.1) and for round c (0.9, 1.9, 2.3); the old tool's stills, drawn again, FAIL in 3 of 3 (8.1, 6.5, 3.5). The dot counts equal W1092's.

## The finding about coloured light (W1092; a GUESS as to cause)

- **Measured by W1092** on three views and two forests, in the Simulator: where the game lights a piece in colour, the light's colour is drawn **stronger than its stored numbers**. New growth's red-brown floor is about 6 levels redder in the game than a plain reading gives. Reading the colour light as wide-colour (Display P3) numbers fits it: floor litter 3.0 down to 1.6 levels off, moss floor 2.9 to 0.8, logs 2.4 to 0.7. Old growth's pale light barely moves (leaf cards 1.7 to 1.2).
- **GUESS:** the cause. W1092 thinks the engine works in wide colour and takes the light pictures as raw numbers. Not proven in the game's code. **Not seen on a phone.** Settled by: reading the engine's colour handling, or one phone photo beside the Simulator still.
- **What it means for art:** a tint painted into a floor or log light picture comes out stronger than the numbers say. **A plain grey shade (a darkening) is not affected.** Grey-lit pieces are not affected.

## Other stills, and how far to trust them

- `ground-shadows/scripts/shade_stills.py` is **true for floors, not for bark**: it reads the still kit at commit f5591b755, older than the game-light switch (ground-shadows `SKILL.md` part 8). W1092 did not move it to the honest tool (it needs its test pictures made again; its own card).
- Any still made by a tool older than 79bf37405 without `--game-light`, or by the new tool with `--all-colour`, lights bark, crowns and old-growth logs in colour. Do not show Luke such a still of those pieces as "what the game draws". That includes every still from the MacBook's own copy of the tool today.
- The chain's own close-up picture of a round now shows the game's look (greyer bark, the game's fog), so it will not look like older rounds' close-ups (W1092's open question 4).
