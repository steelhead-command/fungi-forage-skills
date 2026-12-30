# Where the tools live

Checked Tue 29 Dec 2026. Check again with `scripts/check_paths.py` before you rely on it.

**The one danger:** the tools for real logs, feet and the full sight check lie on different branches. Somebody who starts from the release branch alone does not find them. **Best cure, not done: one card that brings the side-branch tools below onto the release branch.** Tools change nothing in the game.

## On the release line (`ls/candidate-9` and `ls/ground-13`)

| Folder in `W` | For |
|---|---|
| `tools/floor_pieces` | shapes of loose pieces, laying tool `place`, its measurement |
| `tools/frame_cost` | the Mac's own drawing of the forest: time, layers, faces nobody sees, pictures |
| `tools/forest_safety` | seeing through plants, glides through wood |
| `tools/real_log` | logs, stumps, sticks (`pictures.zsh`, `woods.py`, `trim.py`, `join.py`) |
| `tools/real_feet` | feet of old growth |
| `tools/forest_parts/split.py` | cuts the forest file for faster loading |
| `tools/packs/build_packs.zsh` | packs for download |
| `tools/make_wind_reach.swift`, `tools/wind_hiding_check.swift`, `tools/make_baked_sway.py` | wind |
| `tools/forest_air_mac.zsh`, `tools/forest_air_trees.swift` | what falls |
| `Audio/Ambience/tools` | wind sound |
| `Art/floor_pieces` | pictures of the pieces, `CONES.md` |
| `Art/maps/oregon/stands/w1284`, `w1288`, `w1272` | bark: small pictures, depth, evening out |
| `Art/maps/oregon/stands/tools` | the first machine, mushroom places |

## Only on a side branch

Fetch one file without changing your copy: `H show "<branch>:<path>" > <where you need it>`

| Tool | Branch |
|---|---|
| `tools/real_log/whole_sight.py`, `lines.py`, `lines.c`; `FungiForage/Tests/WholeForestFacesTests.swift` (the full sight check) | `ls/forest-rebuild` |
| `tools/frame_cost/never.swift` = the words `never` and `without` (faces nobody ever sees) | `ls/real-log-new-growth`, `ls/real-feet` |
| `tools/real_log/oregon_D1S2_woods.json` (new growth's list of logs) | the same two |
| `tools/new_feet`, `tools/feet_moss` (feet of new growth; softer moss edge) | `ls/real-feet` |
| `tools/forest_safety` with `--doubles` (does anything lie twice) | `ls/no-doubles` |
| `Art/maps/oregon/stands/tools_gold` (the set that made today's old growth) | `ls/bark-logs` and other bark and foliage branches; working copy `G/night-run/wt/bark-logs` |

On the branches with `never`, `frame_cost` has no word `logs`; on the release line it is the other way round. Build both.

## On the board (kept, but written for one job)

`B/tools/{macjob,seat,lane,board}.zsh`; `B/sheets/W1269/phone` (timing on the test phone); `B/sheets/W1269/floors-laid` (lays places 2 and 3 again, with its inputs); `B/sheets/W1269/twig-bent`; `B/sheets/W1284/long-mini.zsh` (long test); `B/sheets/W1287/checks`; `B/sheets/W1291/tools` (ground layers); `B/sheets/W1293/tools` (leaves); `B/sheets/W1270/tools`, `W1273/tools`, `W1274/tools`, `W1288/tools`.

**The ones of W1291 and W1293 have fixed paths into a scratch folder that can vanish.** Before the next forest they need their paths as arguments. Card W1294 works on them now. [OPEN] Good places for them later: `W/tools/ground_layers` and `W/tools/leaf_pieces`.

## Was only in a scratch folder: copied into these skills

| Copy | Was |
|---|---|
| `forest-floor-build/scripts/bake_wood.zsh`, `bake_cones.zsh` | the small starters for the shape pictures |
| `forest-floor-build/scripts/place_checks.zsh` | the laying checks with their planted faults |

The copies take their folders as arguments. **They were changed for that and have never been run**, only read by the shell for mistakes. Try them on old growth's known result first.

## Still only in a scratch folder

A scratch folder: `w1269/six/looks.json` (2.2 MB, a copy lies in `B/sheets/W1269/floors-laid/inputs`), helpers of single jobs in `w1279`, `w1291/src`, `w1293/src`. They are not needed for a new forest. Photos: `w1269-wood/in`; the same photos lie in `G/exports/oregon_stands_gold/photos_work` and `G/night-run/floor-sources-W1269`.
