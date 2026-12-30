---
name: forest-floor-build
description: "Builds the ground of ONE forest in Fungi Forage in three layers: the ground picture from hundreds of thousands of modelled needles and crumbs, the loose 3D pieces on it (twigs, sticks, cones, bark flakes, rotten wood, needle clumps) laid in heaps, and dead leaves and fern fronds. With shapes, picture, laying commands, soft shade, hand-over to the game, real numbers from old growth, and what failed. Use after forest-floor-facts and after the logs and tree feet (forest-wood) are final, when a floor is made, changed or laid again. The order of the whole work stands in new-forest. Not for the facts (forest-floor-facts), logs, stumps, feet and bark (forest-wood), light, mist and wind (forest-look), judging (forest-floor-check), or live plants and far trees (forest-dressing)."
---

# forest-floor-build

**DRAFT, NOT LOCKED.** Written Sat 26 Dec 2026 (W1269), rewritten Tue 29 Dec (W1278) after the floor of old growth was really built. Short names and the marks [DONE HERE], [ONLY THOUGHT OUT], [OPEN]: `new-forest/SKILL.md`. Here also: `T` = `W/tools/floor_pieces`.

## In plain words

- The ground is made of three layers. First a picture of the ground, made from very many modelled needles and crumbs. Then real loose things that lie on it. Then a few dead leaves.
- What lies there, how big and how many comes from one card for that forest.
- Things lie in heaps with quiet ground between. They touch, lean on each other and sink in.
- They take their light from the needles round them, and each has a soft shadow.
- They never point at a mushroom. Every spot where one could stand gets the same small gap, taken or empty.
- A change of the ground means laying everything again. So the ground comes first.

## What stands today

| Layer | Old growth | New growth |
|---|---|---|
| Loose pieces | in version 12 at standing places 1 and 3 (V664) [DONE HERE: `B/RESULT-W1269.md`]. Place 2 laid and drawn, hardly seen there because the old ground was full of printed leaves and ferns stand in front | none |
| Ground picture from modelled pieces | a trial on the drawing table, all three places [DONE HERE as a trial: `B/RESULT-W1291.md`]. Goes into the game with card W1294 (V667) [OPEN] | only a trial picture is wanted now (V670) |
| Leaves and fronds | a trial [DONE HERE as a trial: `B/RESULT-W1293.md`]. Both are wanted (V668) [OPEN] | a few brown maple leaves are wanted (V669), later |

**The rule for all three places again on the new ground (V667)** makes the numbers of the loose pieces below the numbers of the OLD ground. They are true for version 12. [OPEN] marks what card W1294 will change.

## Rules that never bend

1. **Never the list of mushrooms.** The laying tool runs in a folder that does not hold it. Every spot and every twin gets the same gap (V237).
2. **Nothing lies over a spot or newly hides one** (`forest-floor-check`, sight rule).
3. **Each thing near its own tree only.** Distances come from the card.
4. **A missing fact stops the step.** Do not guess it here.
5. **Art is never compressed.** `compression: .none`, never the standard choice.
6. **No live light, no engine shadow, no sun painted on a piece:** a copy can lie in any turn.
7. **Files from outside only with Luke's yes, for this forest and this use** (V268, V409).
8. **Off until Luke has seen the running game** (V194). Then on by itself. No row in the Menu (V561).
9. **Who builds does not judge.**
10. Locked files stay as they are (`Baked.usda`, the pick files).
11. **Never bright yellow or orange, never round and pale and smooth.** Those are mushrooms.

## The order

- [ ] **1. The card** says 0 faults, and `ready` says CAN START.
- [ ] **2. A first count.** `python3 -I scripts/floor_plan.py <card> --out <plan.json>`. Exit 0 = it fits, 1 = too much, 2 = a fact is missing, 4 = the limit is borrowed, so only the size is shown. *It counts single pieces laid evenly, not heaps, so it is only a first idea:* it said 5,461 pieces, the real first floor had 4,473. [DONE HERE]
- [ ] **3. Ground layers.** `references/ground-layers.md`. The ground must stand still before anything lies on it. [DONE HERE as a trial] [OPEN in the game]
- [ ] **4. Shapes and their picture.** `references/pieces.md`. A forest of the same trees takes the set that is there (`pnw`). [DONE HERE]
- [ ] **5. One piece of each kind on this forest's own floor,** drawn on the Mac, looked at by a helper who is not told what it is. On grey the colours look right and are not. [DONE HERE]
- [ ] **6. Lay one standing place.** `references/laying.md`. Draw it, one fresh viewer, mend, then Luke. [DONE HERE]
- [ ] **7. Leaves and fronds.** `references/leaves.md`. They go through the same laying tool, not through the trial's own. [ONLY THOUGHT OUT: the trial laid them without knowing the spots]
- [ ] **8. The other places,** each with its own heaps left out so that the limit holds. [DONE HERE: places 1 and 3]
- [ ] **9. Shade and light last.** Shade comes with the laying. If shade is painted into the ground's light picture, that picture is packed again after the last piece has moved. [OPEN]
- [ ] **10. Into the game.** `references/into-the-game.md`. Old strips and lumps go out only after everything new has been read. [DONE HERE]
- [ ] **11. The check** by another helper: `forest-floor-check`. At most two rounds of mending.
- [ ] **12. Luke:** left and right from the running game, and one short film.

## What it costs

| | Version 12 (needle ground) | The film's floor before it |
|---|---|---|
| Things at place 1 | 5,751 | 5,016 |
| Things at place 3 | 4,854, without 7 heaps | none |
| Things at place 2, drawn only | 5,198, without 13 heaps | none |
| Triangles drawn at most | 29,800 | 23,800 |
| Draw calls at most | 40 | 40 |
| Old flat strips and lumps that left | 14,242 triangles | the same |
| Pictures a second, test phone | 55.8 today, 55.7 and 55.5 with | no loss |
| Longest hold in the first 3 s, 72 starts | 120 ms today, 116 and 123 with | - |
| Loading, whole old growth with logs and feet | +1.2 to 1.3 s; allowed are 2 (V646) | - |

From `B/RESULT-W1269.md`. **No iPhone has been measured with any new ground.** [OPEN]

**Speed decides, not memory.** Luke dropped the 12 MB stop (V632). Still write the memory down.

**Cut list if it is too much,** in this order: 1. leave out the heaps that `place net` names. 2. Shade never beyond 3.5 m. 3. `--share 75`. 4. Fewer needle clumps far out.
**Never tried:** laying a place's floor only when the player sets out for it. [ONLY THOUGHT OUT]

## What failed, and why

| What | Why | Instead |
|---|---|---|
| Things laid one by one, evenly | always looks put there | heaps, 1.1 on a square metre, at least 0.4 m apart, quiet ground between |
| Crosses like an X or a T, three of a kind in a line | no wind lays them so | cross at 60 degrees or less and not in the middle; never three in a line |
| Bark flakes in clusters | read as laid tiles | at most 3 in a heap, 3 cm apart |
| Pieces far too dark | they took the light of the bare ground, which is 3.6 to 7 times darker than the needles that lie on it | take the light of the needles |
| Shade hidden | the needle carpet floats about 5 mm over the ground and covered 81 to 86 % of the shade | the shade's rim lies at the needle tips |
| Dark ring round a dark worn cone | a black hole | worn cones keep the weaker shade |
| Frames round rotten wood | its shade reached 8 mm in over the low side and ended in a straight line | shade starts at the rim |
| Simple far cones blinked | one grey never fits: light from the tip 0.44, from the stalk 1.35 | dim by the angle to its tip |
| Far cones with dark steps | the mean was right, the eye saw stripes | look at the picture before you trust a mean |
| Shade out to 4.5 m | 45 draw calls and 7,400 more triangles | 3.5 m |
| Everything sunk into brown | the old ground was one even foam of 53,000 cards with the same clump | the new ground picture |
| Pieces too small to name from standing height | thin twigs are about 2 dots wide | fewer thin things, more cones and wood; tones 1.2 to 1.8 times lighter |
| Any change of the laying moves all later pieces | the seed runs on | choose the heaps to leave out anew, and run every planted fault again |
| Drawing the ground in one go | over 7 GB, the Mac ran short | 64 small tiles, at most 880 MB |
| Taking old flat things out while the game loads | 16 MB more memory; clearing a picture 43 MB | take them out in the forest file |

## Tools

| Tool | Does |
|---|---|
| `scripts/floor_plan.py` | the first count from the card |
| `scripts/bake_wood.zsh`, `scripts/bake_cones.zsh` | start the bakes. Adapted copies, never run in this form |
| `scripts/place_checks.zsh` | every Mac check of a laying, each planted fault first. Adapted copy, never run in this form |
| `T/shapes.py`, `T/wood.py`, `T/cones*.py`, `T/atlas.py` | shapes and picture |
| `T/build.zsh`, then `place` | laying |
| `T/measure.zsh`, `W/tools/frame_cost/build.zsh` | time and pictures on the Mac |
| `B/sheets/W1291/tools`, `B/sheets/W1293/tools` | ground picture; leaves. Fixed paths, see `new-forest/references/where-tools-live.md` |

## Before it can be locked

1. Card W1294 is done and its numbers stand here in place of [OPEN].
2. Luke has read "In plain words" and said yes.
3. The adapted scripts have run once on old growth and gave the known result.
4. It gets its own `check.zsh`, frozen list, lessons and change log.
5. A second forest type built from its card alone would prove the rest. That is not needed for the lock, but it stays marked.
