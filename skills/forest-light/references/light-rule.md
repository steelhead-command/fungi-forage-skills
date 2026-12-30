# The light rule (forest-light)

Written by W1124, Sat 19 Dec 2026, from `B/plans/PLAN-light-skill-1219.md` parts 2a, 2b and 2c. Every file and line below was read again by W1124 on the game line (`NW` = `G/night-run/wt/sunday-candidate`, branch `ls/sunday-candidate-5` at 3a3e13e14) at 23:25 to 23:40 that night. **None had moved.** `scripts/light_rule.py --check-code <game worktree>` reads 24 of them again in a second and fails if one has moved.

**Changed Sun 20 Dec 2026 (W1135, V404; Luke's yes V386), read on the game line `origin/ls/v5-demo` at 365a1499d:** old growth's logs are lit in **colour** now. `FungiV5/Sources/ForageEdition.swift`: the fern path's two loading calls pass `fullColourLight: true, cardLight: true, logLight: true` (lines 169 and 190); the other path is on lines 172 and 187. The game's own gate is unchanged (`FullColourLight.swift` line 69: only where the forest file holds `logs_tile`), so old growth (da371a1e7ce1, which holds `logs_tile.png`) gets colour log light and the third forest (no `logs_tile`) does not. Pinned by `testOldGrowthsLogsAreLitInColourAndTheThirdForestsAreNot` (`FungiForage/Tests/ForestReadTests.swift` line 110); `testNewGrowthsLogsAreLitInColour` is on line 96 now. Old growth's console line is "14 floor slots, 5 light maps" (`B/sheets/W1135/checks/console_after.log` line 68): `logs` is one piece in four parts and counts four slots. Its light memory is 213 MiB as held (was 168: the log light, 3584 x 3584, 49 MiB in colour); the cap's sum is 537.3 MB. `light_rule.json` holds these lines; `--check-code` on a tree at 365a1499d reads 24 of 24 the same. **Where the page below says old growth's logs are grey, 10 / 4, 27 pieces with 17 grey, or names lines 165 to 188 of ForageEdition.swift, it describes the game line of 19 Dec (3a3e13e14).**

Marks: **verified** = W1124 read it in the code or the file. **measured** = a number W1124 measured with the skill's scripts, or one from a named result. **GUESS** = reading cannot settle it; the step that settles it is named.

This page overrides `blender-to-phone/SKILL.md` line 35 ("judge Blender 'phone look' stills by sampling the lightmap in full RGB, as the app does"). The app does that only for the colour-lit pieces below. That line is not edited: another skill's rule needs Luke's OK.

## In plain words

- The game has no lights. Every bit of light and shade is in **light pictures** made in Blender.
- The screen draws **colour x light^2.2 x gain, then fog.**
- The game gives **full-colour light to some pieces only**. Everything else gets **one channel of grey**: the light's brightness.
- So a colour painted into a grey-read light picture is thrown away. Only its brightness is kept.
- A change that only makes a light picture darker survives both readings.

## 1. One rule, three names (verified)

`Kit/Sources/Engine/FullColourLight.swift`:

| What | Where |
|---|---|
| Why: RealityKit hands a forest's light pictures to the look as one channel | header, lines 5 to 9 |
| Colour light goes to a piece named `ground_...` | `prefix`, line 12 |
| ... to a piece named `cards_...` when the card light is on | `cardPrefix`, line 17 |
| ... to the piece named exactly `logs`, when the forest file holds a picture named `logs_tile` | `logPrim`, `logTile`, line 22; the gate, line 69 |
| The rule itself: a piece, or any piece above it, named so. Everything under it inherits | `swap()`'s inner `walk()`, line 84 |
| The colour picture is put into the occlusion slot | lines 88 and 89 |
| It is read raw, with no sRGB step | `decode()`, lines 103 to 105 |
| The console line "Kit full-colour light: N floor slots, M light maps" | line 98 |

**The light picture is found by the piece's NAME, not by what the forest file wires.** `light(for:)`, lines 70 to 82: `ground_core_litter` looks for `ground_core_litter_lm`, then `ground_core_lm`, then `ground_lm`. In all three forest files tonight the picture found by name is the picture the file wires, for every colour-lit piece (measured: `light_rule.py`, CHECK names, 27 + 31 + 23 pieces). A new piece named `cards_x` but wired to another light picture would be drawn with the wrong light. `light_rule.py` fails on that.

**The forest file wires each light picture through its `r` output** (verified with the USD library on all three files). The game was still measured to read brightness, not red (part 5 below).

## 2. Every reader of that code (verified, grep over `Kit`, `FungiV5`, `FungiForage`, `EngineLab`)

- The forest: `Kit/Sources/Engine/ForestWorld.swift` lines 526 and 562, both inside `if fullColourLight`, applied to `patch` only.
- The yard: `FungiV5/Sources/Home.swift` line 1140 (through the `only:` map).
- The floor reader: `Kit/Sources/Engine/ForestSeat.swift` line 43. It uses the same `ground_` prefix, so **renaming a floor piece breaks mushroom seating too**.
- The test: `FungiForage/Tests/ForestReadTests.swift` line 85.
- Two more grep hits are comments only: `ForestWorld.swift` line 518 and `FungiV5/Tests/ForestSeatTests.swift` line 13.

## 3. Per forest, in Fungi Forage (verified)

`FungiV5/Sources/ForageEdition.swift`:

- `forageFernStands` = D1S1 and D5S2, line 126. `cardLight(stand:)`, lines 127 to 129.
- `readForageForest`, line 163: the fern path passes `fullColourLight: true, cardLight: true` and no log light (lines 165 to 167). The other path passes `FloorColourSwitch.applies(...)` and `logLight: true` (line 169).
- `ownForest`, lines 181 to 188, does the same (lines 184 and 187).
- Fungi Forage has its own paths (`FernFloor.swift` line 57, `FloorColour.swift` line 35). They are not this skill's.

**The fern list does more than light.** Every reader of `forageFernStands` and `cardLight(stand:)`: lines 128, 165 and 182, and the test `FungiV5/Tests/ForageEditionTests.swift` lines 74 to 76. Lines 165 and 182 also pick which loader runs. **So a forest is never moved in or out of that list to change its light.**

**The Floor colour switch.** `FungiV5/Sources/FloorColour.swift`: the flag `-floorColourOff` (line 13), `isOn` (lines 18 to 23), `applies` (lines 28 to 30). Old growth and the third forest take the fern path and get colour whatever the switch says. **Off changes only new growth: its floor and its logs both go grey.**

**Pinned by tests.** `FungiForage/Tests/ForestReadTests.swift`, `testNewGrowthsLogsAreLitInColour` (lines 81 to 102): "one channel" means pixel format `r8Unorm`, `r8Unorm_srgb` or `a8Unorm` (line 88); new growth's logs colour with the switch on (lines 95 and 96), one channel with it off (lines 98 and 99), old growth's logs one channel (lines 100 and 101). Also there: the same forest on both loading paths (lines 64 to 76); the W1066 contact shade test (line 109).

**Mushrooms are grey-lit.** They hang under `shared`; colour light goes to `patch` only (`ForestWorld.swift` lines 526 and 562). The look goes on both (`applyBakedLook`, line 705; `make`, line 709; `visit` patch and shared, line 710).

## 4. The pieces, forest by forest (measured: `light_rule.py` on the game line's three forest files; prints in `B/sheets/W1124/rule-three-forests.txt`)

| Forest | Pieces | Colour light | Grey light (one channel) |
|---|---|---|---|
| Old growth D1S1 **since W1135** (da371a1e7ce1) | 27 | **11 pieces, 14 slots:** the ten of the row below and `logs` (one piece in four parts; the file holds `logs_tile.png`) | **16:** ten `bark_` pieces, `wall`, the five 3D crown pieces |
| Old growth D1S1 on 19 Dec (2a71d11c5c9a) | 27 | **10:** `ground_core_litter`, `ground_core_moss`, `ground_mid`, `ground_far`; `cards_leaf`, `cards_fern`, `cards_gspray`, `cards_gspray_mid`, `cards_gimp`, `cards_w68` | **17:** ten `bark_` pieces, `logs`, `wall`, and the five 3D crown pieces `fir3d_crowns`, `fir3d_sapling_cards`, `fir3d_wood`, `tshe3d_crown_cards`, `tshe3d_wood`. All five take their light from `bark_lm.png` |
| New growth D1S2 (314b020085cb), Floor colour on | 31 | **5:** the four `ground_` pieces and `logs` (the file holds `logs_tile.jpg`) | **26:** all eight `cards_` pieces, nine `bark_` pieces, `wall`, eight mushroom home-litter pieces |
| New growth, Floor colour off | 31 | **0** | **31** |
| Third forest D5S2 (74c7c247b4ba) | 23 | **8:** four `ground_` pieces, `cards_fern`, `cards_leaf`, `cards_spray`, `cards_imp` | **15:** seven `bark_` pieces, `logs` (it has `logs_col`, no `logs_tile`), `wall`, six mushroom home-litter pieces |

The sums match `NW/FungiForage/Stands.sha256` lines 23, 85 and 56.

**The game's own console agrees** (measured, `NW/build/w1066/logs/forage_unit.log`): "Kit full-colour light: 10 floor slots, 4 light maps" for old growth (lines 138 and 173); "5 floor slots, 4 light maps" for new growth (lines 209 and 286); "8 floor slots, 4 light maps" for the third forest (lines 370 and 440, the two loads before the line "W1015 D5S2" at 486). `light_rule.py --console-log` reads those lines itself: 10 / 4, 5 / 4, 8 / 4, all equal to what it computes. **Control seen failing:** with the cards line taken out of a scratch copy of `light_rule.json` it computes 4 / 3 for old growth and the third forest and prints FAIL (`B/sheets/W1124/rule-control-cards-line-out.txt`).

**Both moss rounds add a 28th piece, `bark_G_MOSS`.** It reads `bark_lm.png`, so the game lights it grey (measured tonight by `light_lint.py` on rounds b and c).

## 5. The one channel is the light's brightness, not its red (measured)

- `B/RESULT-W1082.md` line 334: read as brightness, the Blender still is 1.1 / 1.3 / 1.5 / 1.2 levels from the Simulator; read as red, 5.0 / 5.4 / 2.9 / 1.1; the old tool 4.3 / 5.5 / 5.6 / 1.0.
- Seen again in `B/RESULT-W1086.md` (lines 6 and 21 to 31): 0.4 to 2.2 levels; moss 84, 99, 60 in the game against 85, 100, 61 in Blender; 44,939 green dots against 43,914.
- The skill's scripts use brightness = 0.2126 R + 0.7152 G + 0.0722 B of the stored values, the same mix the honest still tool uses (`closeup_find1.py` at da7f750db, lines 236 to 240).

## 6. Where the 2.2 power, the gain and the colour meet (verified)

`Kit/Resources/Materials/Baked.usda` (locked, read only, sha256 90a8e79e62b5):

- The rule in words, line 8. The inputs, lines 16 to 25.
- `LightLinear` = light picture to the power 2.2, lines 84 to 90 (the 2.2 is line 88).
- `Light` = times Gain, lines 92 to 98 (Gain wired at line 96).
- `Lit` = colour times light, lines 100 to 106.
- No tone map, line 32. The cutout at 0.5, lines 19, 35 and 36.

`Kit/Sources/Engine/ForestWorld.swift`:

- `BakedSwap` (line 339); `baked()` (line 353) makes one copy a slot (line 357), sets Lightmap and Gain (line 360), and gives white with no gain where there is no light picture (line 361).
- `BakedLook` (line 432): fog #A9B5A6, 0.025 a metre, from 8 m (lines 433 to 435); sky #E6D2A8 and #8EA6B8 (lines 436 and 437).
- `lightGain` (line 497), set from the scene file (line 578).

**Gain = `lightmap_max` x 2^`exposure_stops`, one number a forest:** `Kit/Sources/Engine/Spots.swift` line 63. From the three scene files (measured, `light_rule.py` prints them): old growth 11.277 x 2^0.75 = **18.97**; new growth 28.092, so **47.24**; third forest 11.6444, so **19.58**. Every reader of `lightGain` (grep): only `BakedSwap.make` callers. The forest's is `ForestWorld.swift` line 709. The yard, lab, table map, grow rooms and EngineLab use their own scene's.

**So on the screen: colour x light^2.2 x gain, then fog.** A change that multiplies a light picture by 1 or less needs no change to the gain and survives a grey read. A tint survives only where the game reads colour.

**Added Sat 19 Dec 23:58 (W1092's result):** the game has **one fog and one sky for every forest** and reads no forest file's own (old growth's scene file carries #a3adb0, 0.034, from 15 m; the game still draws #A9B5A6, 0.025, from 8 m). And for colour-lit pieces the colour of the light is drawn stronger than its stored numbers: **GUESS as to cause**, see part 8.

## 7. The light pictures: sizes, how they are stored, memory (measured: `light_budget.py` and `light_levels.py`, prints in `B/sheets/W1124/`)

MiB = dots x bytes / 2^20. Colour-read light is held at 4 bytes a dot. Grey-read light at 1 byte a dot (the Simulator's pixel format; on the phone **GUESS**, settled by W1096's table read in W1111).

| Forest | Colour-read light | Grey-read light | Light as held | Light by the cap's count (x4 for all) |
|---|---|---|---|---|
| Old growth (all PNG) | `ground_core_lm` 4096 (64), `ground_mid_lm` 2048 (16), `ground_far_lm` 1024 (4), `cards_lm` 4096 (64) = **148 MiB** | `bark_lm` 4096 (16), `logs_lm` 2048 (4), `wall_lm` 16 (0) = **20 MiB** | 168 MiB | 228 of the forest's 527.4 MiB (= 553.0 MB, the scene file's number: the same) |
| New growth (JPEG; `cards_lm` PNG) | ground 64 + 16 + 4, `logs_lm` 3584 (49) = **133 MiB** | `bark_lm` (16), `cards_lm` (16), the shared litter light 512 (0.25) = **32.25 MiB** | 165.25 MiB | 262 of 550.4 MiB (577.1 MB: the same) |
| New growth, Floor colour off | **0** | every light picture at 1 byte = **65.5 MiB** | 65.5 MiB | 262 |
| Third forest (JPEG; `cards_lm` PNG) | ground 84, `cards_lm` (64) = **148 MiB** | `bark_lm` (16), `logs_lm` 2048 (4), six litter lights 1024 (1 each) = **26 MiB** | 174 MiB | 252 of 499.5 MiB (523.8 MB: the same) |

- **What-if rows.** Bark to colour: 16 becomes 64, so +48 MiB a forest if the first grey copy is let go, +64 if it is kept (critic a's figure, `B/reviews/W1084-critic-ios.md` line 31). **GUESS** until the phone says (W1111). Old growth's logs to colour: +12 MiB at 2048 (+16 if the grey copy is kept).
- **At load** the colour-read pictures exist twice for a moment: RealityKit's grey copy, then the colour copy (an estimate by critic a, same file, line 48: a spike of roughly 150 to 200 MB).
- **Empty room** (dots that hold no light): old growth `bark_lm` 31 %, `logs_lm` 34 %; new growth `bark_lm` 46 %, `cards_lm` 33 %; third forest `bark_lm` 59 %, `cards_lm` 62 %.
- **Brightness steps on the near floor** (`ground_core_lm`): the middle half of the dots spans 13.3 stored levels in old growth, 9.7 in new growth, 24.1 in the third forest (14, 11 and 25 whole levels counting both ends, which is how the plan counted); the medians are 44, 41 and 32 of 255. `blender-to-phone/SKILL.md` line 98 asks for more than about 20. The cause is one gain a forest, set by the brightest dots (its line 99). `light_levels.py` flags 11 of the 28 light pictures for few steps.
- **How coloured the near floor's light is** (strength of the picture's mean colour, exact sums): old growth **0.21** (mean 47.5, 45.8, 37.8); new growth **0.37** (51.9, 43.5, 32.8); third forest **0.46** (51.2, 38.3, 27.5). New growth's log light: 0.44 (36.6, 32.4, 20.6): it carries the logs' colour (W1059).
- **Bark light is bluish and near neutral:** old growth mean 63.2, 67.7, 70.7. A grey read drops 5.8 levels of colour from it on average; 95 dots in 100 lose 8.6 levels or less; 0.8 % of its dots are green.
- **Home-litter pieces are not a light problem:** their light is near neutral (a grey read drops 2.2 levels in new growth, 4.4 to 4.9 in the third forest) and their colour is in their own colour picture.

## 8. Still GUESS

| GUESS | Settled by |
|---|---|
| Grey light costs 1 byte a dot on the phone; how many mip levels a light picture has there | W1096's picture table with pixel format, read in W1111 |
| The first grey copy of a re-read light picture is let go (so bark in colour is +48, not +64 MiB) | The same phone table, before and after, if recipe R6 is ever run |
| **Where the game lights a piece in colour, the light's colour comes out stronger than its stored numbers, as if they were Display P3 numbers** (W1092, 19 Dec 23:55: new growth's floor about 6 levels redder; the fit measured on three views and two forests in the Simulator; old growth's pale light barely moves). The cause is unproven and it has not been seen on a phone. A plain grey shade is not affected; grey-lit pieces are not affected. `B/RESULT-W1092.md` part 4 | Reading the engine's colour handling, or one phone photo beside the Simulator still (W1092's open question 1). Until then: treat a tint in a colour-read light picture as stronger than its numbers; the lost-colour check does not measure this |
| The lint's pass marks (plus 2 levels, plus 5 points, plus 1 level) hold on other rounds | The next two deliveries it is run on (W1102, W1105); tonight's come from one pair of moss rounds and one shade job |
