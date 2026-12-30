# Golden case (forest-light)

Written by W1125, Sat 19 Dec 2026 (night). The stored pictures are **not copied** here: each is named by its path and its sha256, where it lies [p]. If one is gone or changed, the replay prints MISSING or CHANGED and fails.

Short names: **B** = `Mushroom-Game/handoff/foliage/board` · **G** = `Mushroom-Game`.

## In plain words

- The skill keeps two old cases whose answers are known. Each check is run on them again after any change to the skill.
- **Case 1, the truth check.** On 19 Dec the old Blender picture of moss round b showed green moss on the bark. The real game showed far less. That picture **lied**. Later the game-light picture of round c **told the truth**. The truth check must say FAIL for the first pair and PASS for the second, in all three views.
- **Case 2, the lost-colour check.** Moss round b must be refused, round c must pass, and the medium ground shade must pass.
- **These folders must stay off every delete list:** `G/exports/oregon_stands_gold/_w1061/stills/`, `_w1082b/stills/`, `_w1082c/proof/`, `_w1082c/final/stills/`, the three delivery folders named in case 2 (`W1082b_delivery`, `W1082c_delivery`, `G/exports/oregon_stands/W1064_delivery/off`), and `B/sheets/W1085/stills/`, `B/sheets/W1086/stills/`.

## Case 1: the truth check ("the kit tells a lying still from a true one")

Run it again (about 5 s, peak 215 MB, MacBook, plain `python3`):

```
python3 B/skills-draft/forest-light/scripts/truth_check.py --golden
```

It ends 0 only if the lying pair printed FAIL in 3 of 3 views **and** the true pair printed PASS in 3 of 3. Print of 19 Dec: `B/sheets/W1125/golden-replay.txt`.

| Pair | View | Bark | Bark higher | Floor | Moss (green changed dots) | Worst box | Moss box green, game / still | Frame green, game / still | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| **W1085: round b in the game against the old tool's still** | view 2 turn 2 (Luke's trunk) | 6.2 | 7.2 | 0.9 | 8.1 | **8.1** | 31,553 / 48,654 = **0.65** | 142,205 / 157,761 = 0.90 | **FAIL** |
| | view 2 turn 4 (the hemlock) | 6.0 | 6.5 | 0.9 | 5.2 | **6.5** | 41,636 / 73,930 = **0.56** | 228,451 / 261,101 = 0.87 | **FAIL** |
| | view 1 turn 4 (the big firs) | 0.9 | 2.8 | 1.2 | 3.5 | **3.5** | 37,152 / 58,483 = **0.64** | 44,955 / 71,026 = 0.63 | **FAIL** |
| **W1086: round c in the game against the game-light still** | view 2 turn 2 | 0.6 | 0.7 | 0.8 | 1.0 | **1.0** | 45,467 / 43,914 = 1.04 | 123,799 / 115,171 = 1.07 | **PASS** |
| | view 2 turn 4 | 1.9 | 1.0 | 1.8 | 0.7 | **1.9** | 69,451 / 69,446 = 1.00 | 239,420 / 222,802 = 1.07 | **PASS** |
| | view 1 turn 4 | 0.5 | 2.3 | 1.2 | 1.6 | **2.3** | 49,509 / 49,053 = 1.01 | 61,319 / 60,402 = 1.02 | **PASS** |

- All numbers **measured** by W1125 on the stored files. Levels are of 255: the mean, over red, green and blue, of the gap between the game's and the still's mean colour of the box.
- Pass marks [p] (in `light_rule.json`, not changed): every box within 2.5 levels; green dots, game over still, 0.85 to 1.15, in the moss box and in the frame.
- **Why both kinds of line are judged:** the frame's green count alone would have passed the lying still in two of three views (0.90 and 0.87). The moss box's green count (0.65, 0.56, 0.64) and the box colours catch it in all three.
- The floor box is within 1.2 levels in both pairs. That is right: the floor is colour-lit, so even the old tool drew it truly. The lie was in the grey-lit bark and moss.
- Against the plan's one-off measure of the same files (part 7, C11): the worst boxes are the same (8.1, 6.5, 3.5 and 1.0, 1.9, 2.3). Two frame green ratios moved by 0.01 (0.88 to 0.87, 1.03 to 1.02) because the far backdrop is now left out of the frame count.

### What is left out of the frame counts, and what is a guess

- **The game's own clock, basket badge and buttons:** rows 0 to 140, rows 2415 to 2622, and the badge at rows 190 to 335, columns 975 to 1206 (from W1086's `pairs.py`). 451,977 dots.
- **The far backdrop:** rows 140 to 800, the whole width [p]. 762,465 dots. **GUESS:** this band was set by eye for these three standing views (the far forest shows above about row 800). No second "before" shot of these three views is stored, so the band is not proven on them. Near trunks cross the band; they are left out of the frame count too, but a box on them is still measured.
- How big the backdrop effect is, **measured** on W1086's three stored repeat shots (other views; the same build launched twice; dots differing by more than 14 levels outside the buttons): 73, 3,318 and 3,871 of 3.16 million. W1086 itself reported 3,416 for one view (`B/RESULT-W1086.md` line 89).
- **The stored game stills are JPEG copies, the Blender stills are PNG.** Measured: one shot saved as JPEG at two qualities differs from itself by more than 14 levels in 23,130 and 34,698 dots (W1085's and W1086's "before" of view 2 turn 2 and view 1 turn 4 are one shot saved twice). Saving the Blender stills as JPEG too moves the frame green ratio of the true pair from 1.075 to 1.056 (view 2 turn 2). So about 1 to 2 points of that ratio is JPEG noise. Box colours are not touched by it. `truth_shoot.zsh` writes PNG; measure PNG when there is one.
- W1086's "before" of view 2 turn 4 is a **new shot**, not W1085's: the driver aims to within 0.02 of a radian, which is up to about 20 dots across. A pair's before and after are two launches, so their "changed" masks carry that slide. The check reports the overlap of the two masks before and after sliding the still (84 to 87 % as shot, 87 to 92 % after a slide of 4 to 12 dots); it does not judge it.
- For a new truth check: shoot the "before" view twice and pass the second shot with `--repeat`; the check then prints how many dots differ between the two, in the counted area and in the masked band.

### Extra, not part of the replay: the honest tool's stills (W1092)

W1092 finished at 23:55 and drew the same three views with the honest tool and, again, with the old tool. W1125 ran the truth check on them (print: `B/sheets/W1125/extra-w1092-stills.txt`). **Same game pictures; only the Blender still differs.**

| Game pictures | Blender still | Worst box, three views | Moss box green, game / still | Verdict |
|---|---|---|---|---|
| Round b (W1085) | old tool, drawn again (`old_t`, `old_b`) | 8.1, 6.5, 3.5 | 0.65, 0.56, 0.64 | FAIL 3 of 3 |
| Round b (W1085) | honest tool (`new_t`, `new_b`) | 1.0, 1.7, 2.1 | 1.03, 0.98, 1.01 | PASS 3 of 3 |
| Round c (W1086) | honest tool (`new_t`, `new_c`) | 0.9, 1.9, 2.3 | 1.02, 1.00, 0.98 | PASS 3 of 3 |

- The dot counts equal W1092's own (30,597 against 31,553 on Luke's trunk), so two tools written apart agree.
- These stills lie in `G/exports/oregon_stands_gold/_w1092/stills_png/` (171 MB). They are **not** in the replay, because nobody has said that folder is kept. If the front desk keeps it, add the three pairs to the block below.
- "Bark higher" at view 1 turn 4 is 2.1 to 2.3 levels with every tool, 0.2 under the mark. W1092 did not find the cause. If a later true still fails only there, look at that box before blaming the still.

## Case 2: the lost-colour check

Each run is about 4 s, peak 900 MB. Prints of 19 Dec: `B/sheets/W1124/`.

| Run | Command (from `B/skills-draft/forest-light/scripts/`) | Must print |
|---|---|---|
| Red: moss round b | `python3 light_lint.py <game old growth> G/exports/oregon_stands_gold/W1082b_delivery/engine/oregon_D1S1_patch.usdz` | **LOST COLOUR**, exit 1. 1,104,008 new bark-light dots, dropped colour 27.5 against the picture's own 8.6; green 33.2 % against 0.8 % |
| Green: moss round c | `python3 light_lint.py <game old growth> G/exports/oregon_stands_gold/W1082c_delivery/engine/oregon_D1S1_patch.usdz` | **PASS**, exit 0. 799,717 dots, 8.5, 1.1 % |
| Green: medium shade | `python3 light_lint.py <W1064 off file> <game new growth>` | **PASS**, exit 0. Cards light 3,846 dots, 7.8 down to 6.0; floor light 139,635 dots, none brighter by over 3 |

| File | sha256, first 12 | Where |
|---|---|---|
| The game line's old growth | 2a71d11c5c9a | NW `FungiForage/Stands/oregon_D1S1/oregon_D1S1_patch.usdz` (at 3a3e13e14) |
| Moss round b | 5e29b7842662 | `G/exports/oregon_stands_gold/W1082b_delivery/engine/oregon_D1S1_patch.usdz` |
| Moss round c | 4937c310ff62 | `G/exports/oregon_stands_gold/W1082c_delivery/engine/oregon_D1S1_patch.usdz` |
| W1064 `off` (new growth before the shade) | 6aeb44137d83 | `G/exports/oregon_stands/W1064_delivery/off/oregon_D1S2_patch.usdz` |
| The game line's new growth (medium shade) | 314b020085cb | NW `FungiForage/Stands/oregon_D1S2/oregon_D1S2_patch.usdz` |

The rule's own golden numbers of 19 Dec (10 / 4, 5 / 4, 8 / 4 against the game's console lines; the control with the cards line taken out must FAIL) are in `B/sheets/W1124/rule-*.txt`. Since W1135 old growth is 14 / 5: case 3.

## Case 3: old growth's logs in colour, and a light picture that changed size (added Sun 20 Dec 2026, night)

W1135 (V404; Luke's yes V386) lit old growth's logs in colour. W1134's delivery made the log light bigger (2048 to 3584), which the lost-colour check could not measure. Prints of 20 Dec: `B/sheets/UPKEEP-1220-NIGHT/`.

| Run | Command (from `B/skills-draft/forest-light/scripts/`) | Must print |
|---|---|---|
| Green: the rule on today's old growth | `python3 light_rule.py <W1134 file>` | **14 floor slots, 5 light maps**; CHECK console PASS (the game printed 14 / 5); "30 pieces measured, 14 colour-lit"; `logs` four times COLOUR |
| Red: the control | the same with `--rule <a scratch copy of light_rule.json with the logs line taken out>` | 10 floor slots, 4 light maps; CHECK console **FAIL**, exit 1 |
| Green: the third forest | `python3 light_rule.py <the third forest's file>` | 8 floor slots, 4 light maps; `logs` grey |
| Green: the code lines | `python3 light_rule.py --check-code <a tree at 365a1499d>` | 24 code lines measured, 0 moved or gone |
| Green: the resized log light, rule of today | `python3 light_lint.py <W1067 medium file> <W1134 file>` | **PASS**, exit 0. `logs_lm.png` 2048x2048 to 3584x3584, read as COLOUR; 8,282,137 dots measured; a grey read would drop 22.0 against the picture's own 7.8; green 17.1 % against 6.4 %. Peak 462 MB |
| Red: the same pair, rule of before W1135 | the same with `--rule <light_rule.json as it was on 19 Dec: old growth log light off>` | **LOST COLOUR**, exit 1, the same numbers, read as GREY |

| File | sha256, first 12 | Where |
|---|---|---|
| W1134's delivery = the game line's old growth at 365a1499d | da371a1e7ce1 | `G/exports/oregon_stands_gold/W1134_delivery/engine/oregon_D1S1_patch.usdz` |
| W1067's medium file = the game line's old growth before W1135 | df9ed49398e3 | `G/exports/oregon_stands_gold/W1067_delivery/medium/engine/oregon_D1S1_patch.usdz` |
| The third forest at 365a1499d | 74c7c247b4ba | in the game repo, `FungiForage/Stands/oregon_D5S2/oregon_D5S2_patch.usdz` |
| The game's console lines | | `B/sheets/W1135/checks/console_after.log` line 68 (14 / 5), `console_base.log` line 68 (10 / 4) |

What is a guess: that the game makes no slot for a mesh's own look when its parts take every face. It fits the one file that has such a mesh (the game counts 4 slots on a mesh with its own look and four parts). A mesh with a face that no part takes has not been seen in a real forest file.

## The truth kit's other stored pieces

| Piece | sha256, first 12 | From |
|---|---|---|
| `truth_driver/project.yml` | 348341fc2ed4 | NW `build/w1081/driver/project.yml`, byte for byte |
| `truth_driver/Host/App.swift` | ba2aa33ca828 | NW `build/w1081/driver/Host/App.swift`, byte for byte |
| `truth_driver/UITests/Drive.swift` | 939aaf76661f | NW `build/w1081/driver/UITests/Drive.swift`, byte for byte (the plain driver, 91 lines) |
| `truth_driver/Drive_w1086.swift` | f10df05f6326 | `B/sheets/W1086/stills/Drive_w1086.swift`, byte for byte (180 lines: the plain driver's first 90 lines, then the test that reads a plan) |
| `truth_driver/plan_three_views.txt` | 0507f05dfd01 | new: the three golden views, from W1086's `plan_main.txt` lines 1 to 3 and 12 to 13 |

- The two Swift files hold the same class, so only one may be built. `truth_shoot.zsh` lays `Drive_w1086.swift` in as `UITests/Drive.swift` in its scratch copy, as W1086 did.
- **The driver opens old growth only.** The forest (`-stand D1S1`) and the game's id are written in its two launch lines (28 and 100). `truth_shoot.zsh` stops before any build if `--stand` or `--bundle` does not match the driver's text. Another forest needs those two lines changed by the card that uses it.
- A NW build folder can be cleared; these copies are why the skill keeps its own.

## The boxes and the stored stills (read by `truth_check.py --golden`, and by `--boxes references/golden-case.md`)

Rows and columns are dots of the 1206 x 2622 picture, `[from, to)`. `piece` names the piece a box lies on, so the check can print which light the rule gives it. The boxes are W1085's and W1086's (`meas.py`, `meas_c.py` lines 12 to 14).

```json golden-case
{
 "forest": "D1S1",
 "size": [
  1206,
  2622
 ],
 "views": {
  "v2_turn2": {
   "what": "view 2, turn 2: Luke's trunk",
   "blender": "p1_u2",
   "hud": [
    [
     0,
     140,
     0,
     1206
    ],
    [
     2415,
     2622,
     0,
     1206
    ],
    [
     190,
     335,
     975,
     1206
    ]
   ],
   "backdrop": [
    [
     140,
     800,
     0,
     1206
    ]
   ],
   "boxes": {
    "bark": {
     "rows": [
      1150,
      1300
     ],
     "cols": [
      640,
      760
     ],
     "piece": "bark_"
    },
    "bark_high": {
     "rows": [
      400,
      1000
     ],
     "cols": [
      650,
      750
     ],
     "piece": "bark_"
    },
    "floor": {
     "rows": [
      1600,
      1750
     ],
     "cols": [
      400,
      1000
     ],
     "piece": "ground_core_litter"
    },
    "moss": {
     "rows": [
      1300,
      1600
     ],
     "cols": [
      520,
      800
     ],
     "piece": "bark_G_MOSS",
     "measure": "green"
    }
   }
  },
  "v2_turn4": {
   "what": "view 2, turn 4: the hemlock",
   "blender": "p1_u4",
   "hud": [
    [
     0,
     140,
     0,
     1206
    ],
    [
     2415,
     2622,
     0,
     1206
    ],
    [
     190,
     335,
     975,
     1206
    ]
   ],
   "backdrop": [
    [
     140,
     800,
     0,
     1206
    ]
   ],
   "boxes": {
    "bark": {
     "rows": [
      1300,
      1650
     ],
     "cols": [
      640,
      740
     ],
     "piece": "bark_"
    },
    "bark_high": {
     "rows": [
      500,
      1200
     ],
     "cols": [
      640,
      740
     ],
     "piece": "bark_"
    },
    "floor": {
     "rows": [
      1960,
      2150
     ],
     "cols": [
      300,
      1000
     ],
     "piece": "ground_core_litter"
    },
    "moss": {
     "rows": [
      1700,
      1960
     ],
     "cols": [
      520,
      880
     ],
     "piece": "bark_G_MOSS",
     "measure": "green"
    }
   }
  },
  "v1_turn4": {
   "what": "view 1, turn 4: the big firs",
   "blender": "p0_u4",
   "hud": [
    [
     0,
     140,
     0,
     1206
    ],
    [
     2415,
     2622,
     0,
     1206
    ],
    [
     190,
     335,
     975,
     1206
    ]
   ],
   "backdrop": [
    [
     140,
     800,
     0,
     1206
    ]
   ],
   "boxes": {
    "bark": {
     "rows": [
      900,
      1150
     ],
     "cols": [
      60,
      330
     ],
     "piece": "bark_"
    },
    "bark_high": {
     "rows": [
      300,
      800
     ],
     "cols": [
      60,
      330
     ],
     "piece": "bark_"
    },
    "floor": {
     "rows": [
      1500,
      1900
     ],
     "cols": [
      200,
      1000
     ],
     "piece": "ground_core_litter"
    },
    "moss": {
     "rows": [
      1100,
      1450
     ],
     "cols": [
      0,
      1206
     ],
     "piece": "bark_G_MOSS",
     "measure": "green"
    }
   }
  }
 },
 "pairs": [
  {
   "name": "W1085 pair: round b in the game against the old tool's still (the lying still)",
   "expect": "FAIL",
   "views": {
    "v2_turn2": {
     "game_before": {
      "path": "B/sheets/W1085/stills/base_v2_turn2.jpg",
      "sha256": "8bc1f5c13a81c2f23a835e97bb483af976ed285f36b5d49bdc3e2b27cfe922df",
      "bytes": 1381707
     },
     "game_after": {
      "path": "B/sheets/W1085/stills/roundb_v2_turn2.jpg",
      "sha256": "3c8dbd236326caf2c176c670bfac5901c465986eaeb621093c4fe8150bc8950d",
      "bytes": 1373363
     },
     "still_before": {
      "path": "G/exports/oregon_stands_gold/_w1061/stills/p1_u2_t.png",
      "sha256": "4631b6cb56b8ab82f27c2c60c6a1d9d1bc605ede1c40b8c28d8628a896a4b6e3",
      "bytes": 5578825
     },
     "still_after": {
      "path": "G/exports/oregon_stands_gold/_w1082b/stills/p1_u2_b.png",
      "sha256": "3d946b1f214687eec9ba37196197bd68c71e2a7742ad515e3e636cb7709b21aa",
      "bytes": 5561171
     }
    },
    "v2_turn4": {
     "game_before": {
      "path": "B/sheets/W1085/stills/base_v2_turn4.jpg",
      "sha256": "1952248cd8d2caeb90bb9815768d93e182f275b11a93736d5d8f98bcc62a9839",
      "bytes": 1325257
     },
     "game_after": {
      "path": "B/sheets/W1085/stills/roundb_v2_turn4.jpg",
      "sha256": "ef203eec7f32c8d9e7293a671b5bf0ce14d87aa7daef33ffefb7236df122050b",
      "bytes": 1311563
     },
     "still_before": {
      "path": "G/exports/oregon_stands_gold/_w1061/stills/p1_u4_t.png",
      "sha256": "b71798e37657252ce34b95d0b58deb6c434ff76f707e253b9a81577ff6e731f2",
      "bytes": 5521629
     },
     "still_after": {
      "path": "G/exports/oregon_stands_gold/_w1082b/stills/p1_u4_b.png",
      "sha256": "8c21f2bf6d8094ce26547c16fd9dd8b4792cdeb91689ce5b573e5cc13a73e8c6",
      "bytes": 5494706
     }
    },
    "v1_turn4": {
     "game_before": {
      "path": "B/sheets/W1085/stills/base_v1_turn4.jpg",
      "sha256": "0777ceb9fc29fef59ba8ddd6407988d3cfacffc387d17a4a0f985ec44a50c3eb",
      "bytes": 1612909
     },
     "game_after": {
      "path": "B/sheets/W1085/stills/roundb_v1_turn4.jpg",
      "sha256": "dc9f916fdf37541e09e3c45211d06781e43c0a6a2dc47768d0663509f4441453",
      "bytes": 1605522
     },
     "still_before": {
      "path": "G/exports/oregon_stands_gold/_w1061/stills/p0_u4_t.png",
      "sha256": "43cb131a33c71be22ed910a99a3fb53e12b877a14b7bb9587e73979b1d4b7609",
      "bytes": 6003899
     },
     "still_after": {
      "path": "G/exports/oregon_stands_gold/_w1082b/stills/p0_u4_b.png",
      "sha256": "868e6bfa031f3ba8f0897c9985ae6e9ed1205156f0e71c85d02fa6bd0cd2fe04",
      "bytes": 5998039
     }
    }
   }
  },
  {
   "name": "W1086 pair: round c in the game against the game-light still (the true still)",
   "expect": "PASS",
   "views": {
    "v2_turn2": {
     "game_before": {
      "path": "B/sheets/W1086/stills/base_v2_turn2.jpg",
      "sha256": "29930ce5ce6aa4762546d649d27c9bf685f9f1d3e5e54a94295b457b0e14aa44",
      "bytes": 659652
     },
     "game_after": {
      "path": "B/sheets/W1086/stills/roundc_v2_turn2.jpg",
      "sha256": "c4c02022ffd28f3b3dc030425b508d768dbb6aa591ad058e8f9b8d5b4e43b17f",
      "bytes": 653991
     },
     "still_before": {
      "path": "G/exports/oregon_stands_gold/_w1082c/proof/p1_u2_gt_bw.png",
      "sha256": "2b413dc905681c10524219e5f64d7ace6d2fb54a6f3e5847a99f8d0def2eb1c6",
      "bytes": 5562053
     },
     "still_after": {
      "path": "G/exports/oregon_stands_gold/_w1082c/final/stills/p1_u2_c.png",
      "sha256": "ca13ddca1f605fc41a8a50d5835dabf2946c17be6e2c6e1af414a6bcf4aa1e32",
      "bytes": 5539821
     }
    },
    "v2_turn4": {
     "game_before": {
      "path": "B/sheets/W1086/stills/base_v2_turn4.jpg",
      "sha256": "c5c8c4597fc30e2dc3d4cc559d6252eca3a6b9ce5a5a7f190fa3e6f691f44875",
      "bytes": 636742
     },
     "game_after": {
      "path": "B/sheets/W1086/stills/roundc_v2_turn4.jpg",
      "sha256": "11a60bb19d9d52bee29b07004a8582de603cf16cef99220998e99eb794f6268c",
      "bytes": 626568
     },
     "still_before": {
      "path": "G/exports/oregon_stands_gold/_w1082c/proof/p1_u4_gt_bw.png",
      "sha256": "743420c7922e295a0f5fc0b1cb459ff881955241b19794440232176793659086",
      "bytes": 5505063
     },
     "still_after": {
      "path": "G/exports/oregon_stands_gold/_w1082c/final/stills/p1_u4_c.png",
      "sha256": "e8c81204335a4168eb9f2e2a1a4b8aa0690828766f8feda8f222d96e3d0294db",
      "bytes": 5472428
     }
    },
    "v1_turn4": {
     "game_before": {
      "path": "B/sheets/W1086/stills/base_v1_turn4.jpg",
      "sha256": "75793149dfe2acffae5845e82238903cf550af9d1e4c7bf6434bc9fc64e9e4da",
      "bytes": 797192
     },
     "game_after": {
      "path": "B/sheets/W1086/stills/roundc_v1_turn4.jpg",
      "sha256": "5fb59b6d81291689cd2cc0d30bf872bde4eb6fff8c0a68303df06e8cd3c2c650",
      "bytes": 786351
     },
     "still_before": {
      "path": "G/exports/oregon_stands_gold/_w1082c/proof/p0_u4_gt_bw.png",
      "sha256": "c635121643a8a76022ab26c25d7173ac46aa35ea4f14a0298e42d4031dbc590a",
      "bytes": 5981757
     },
     "still_after": {
      "path": "G/exports/oregon_stands_gold/_w1082c/final/stills/p0_u4_c.png",
      "sha256": "23d6d69c927f4346e3a8c9122520b4cbfda1f371de5de529ae65bb4512c3ac8a",
      "bytes": 5945769
     }
    }
   }
  }
 ]
}
```
