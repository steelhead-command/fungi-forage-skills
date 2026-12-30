# Laying: where a piece goes, how it sits, and why it tells nothing

[DONE HERE for old growth, places 1 and 3: `B/RESULT-W1269.md`]. Numbers are those of version 12. **They will change with the new ground (card W1294).** [OPEN]
**Where the card names a strength, an amount, a size or a distance, the card's number counts.**

## 1. The commands

Build once: `NICE=10 JOBS=2 zsh T/build.zsh <out>/place`. First `swiftc -frontend -parse T/*.swift`: a typing error costs a turn in the queue.

**The input folder `<in>` holds six files and nothing else.** The tool refuses more.

| File | z counts to the |
|---|---|
| `oregon_<id>_patch.usdz`, the forest | south |
| `oregon_<id>_standing.json`, the standing places alone: `{"standing": [{"view": 0, "x": .., "y": .., "z": ..}]}`. Copied out of the spots file, because that one also lists mushrooms. Example: `B/sheets/W1269/floors-laid/inputs/oregon_D1S1_standing.json` | north |
| `oregon_<id>_places.json`, all spots, no word on which are taken | north |
| `<card>.json` | |
| `<set>_shapes.bin`, `<set>_shapes.json` | |

With new logs four more: `oregon_<id>_log.bin`, `_log.json`, `_oldlogs.bin`, `_oldlogs.json`. **So the logs come first.**

| Command | Does |
|---|---|
| `python3 -I scripts/floor_plan.py <card> --looks <looks.json>` | the long list of looks that the others count over |
| `place lay <in> <out> --places 0 --more [--seed 1273]` | lays. `--more` = heaps, the game's way. `--places 0,1,2` counts from 0 |
| `... --feet <folder>` | leaves out what the new tree feet would cover (`oregon_<id>_feet.json`, `.bin`) |
| `... --high --besides 1.5 --limit 29800` | the fuller needle ground: pieces nearer the needle tips, 1.5 times the amounts besides the heaps |
| `... --fine-sticks` | finer long sticks, for a place that has room |
| `... --without 48,35,18` | leaves out these heaps |
| `place net <in> <out> <looks.json> <heaps.json>` | which heaps crowd which look. **Look where a heap lies before you take it out** |
| `place room <in> <out> <looks.json>` | how many copies of each shape are ever drawn at once; writes it into the forest's file |
| `place check <in> <out> <looks.json>` | the tests without a picture |
| `place measure <in>` | share of moss, floor near a log, what a log is |
| `python3 T/join_places.py` | joins places that were laid apart into one set of files |
| `lay --twins` | also writes the twins, **only into scratch, deleted after the count** |
| `lay --spoil lift` (or even, some, low, ovals, under, neat, wide, hole) | a wrong floor on purpose, only into scratch |

**Places 2 and 3 of old growth again, byte for byte:** `zsh B/sheets/W1269/floors-laid/lay.zsh <working copy> <empty folder> 2|3`. That is the best example of a whole call with all inputs. The tones are no bytes but words in the floor's list: thick twig, thin twig and clump 1.8 1.28 0.92, flake 1.5 1.2 1.0.

**How long:** the first place took 7.5 hours with the tool written on the way. Later two more places and the fuller ground took about 2.1 hours to the drawing.

## 2. The forest the tool reads must be the forest of the game

The game leaves things out while it reads the file (vine maples, the old strips and lumps). A tool that does not do the same measures a forest nobody plays. *Check:* the tool counts as many triangles as the game.

Some forest files hold litter rings named after the file's first mushrooms. The tool reads only the meshes the card names, and never prints those names.

**It checks its own signs:** of the spots inside the new floor at least 95 of 100 lie within 3 cm of the floor or log under them.

**What is a log?** A joined part of the log mesh at least `log_over` long (old growth 1 m). Taking every bit for a log once put 89 % of the floor "near a log"; real logs gave 17 %.

## 3. Heaps

| Rule | Number |
|---|---|
| heaps on a square metre | 1.1 |
| middles of two heaps apart | at least 0.4 m |
| between them | quiet ground, needles only |
| inside a heap | things touch, lean on each other, cross, sink by chance |
| two sticks cross | at 60 degrees or less, not in the middle. No X, no T |
| three of a kind | never in a line |
| bark flakes | at most 3 in a heap, at least 3 cm apart |
| needles at the foot of a big cone | at 180 of 327 cones |
| floor laid | a circle of 5 m round each standing place, the same everywhere in it, thinning at the edge |

**No small islands round far spots:** they would show from near where one can stand.
The order of laying: cones from 4 cm, long sticks, rotten wood, flakes, thick twigs, thin twigs, small cones, clumps. So everything that a twig may cross lies there first.

**One seed, same bytes.** Never the clock. **Say beforehand by which rule a laying is chosen,** and test it from views nobody chose by. Three layings by chance alone gave 17, 25 and 39 blinking dots.

## 4. Near its own tree

From the card's `spread`: full amount up to `full`, nothing beyond `none`. In old growth: fir cones 10 m from a Douglas-fir; flakes 6 m, half to 10; twigs 6 m from a fir, 4.5 from a hemlock; hemlock cones 4.5 m, fewer to 6; rotten wood half a metre from a log.
A new forest without a measured distance: the crown's reach for twigs and needles, a seventh of the tree's height for cones. Flag it guessed. [ONLY THOUGHT OUT]

## 5. Spots and twins

**The same at every spot and every twin, taken or empty:**
- no part of a solid piece within 8 cm, no middle of one within 12 cm; no clump within 5 cm;
- nothing taller than 3 cm within 25 cm;
- no shade within 5 cm;
- nothing cuts a line of sight: 120 lines from the standing place and 120 from the close look, to a pretend mushroom 7 cm wide and 9 cm high.

**A twin** is a point with the same gap where none may ever stand: same ground, same distance to wood and to the player.
*Proof* [DONE HERE]: `python3 T/same_round.py`: 20 floors with 20 seeds, pieces within 30 cm of each spot against its twin: ratios 0.99 and 0.97 (0.9 to 1.1 passes).

**Never write down where a spot is.** Not in a note, a log, a picture or a file name.

## 6. How a piece sits

Measured under the finished near shape on a height map of 2.5 mm: floor, logs, and the top of every piece already laid. **In old growth the needles float about 5 mm over the ground.** Pieces lie in the needles, not on the bare ground.

| Thing | Sinks by |
|---|---|
| open fir cone | a fifth of its thickness |
| worn cone | half |
| rotten wood | 25 to 45 % |
| twig, stick, flake, small cone | about 15 % |
| clump | nothing |

A twig over a twig has air under it, and that is right. A test that forbids it fails every good floor.
Copies may turn flat on the ground, never roll over: the picture was made for one top side.
Sizes by chance between the card's `low` and `high`. Cones only 0.8 to 1.25 times in length, or the stretched grain shows.

## 7. Light and shade

- **Light:** what the needles have, brightness only. Not the bare ground's (3.6 to 7 times darker), not its colour (twigs turn green on moss).
- **Shade:** one see-through sheet that follows the ground. Never a flat oval: such an oval lay partly under the ground at 56 of 100 places.

| | Strength at the edge | Reaches |
|---|---|---|
| most things | 0.55 | two heights, at most 3 cm; twigs 1.5 heights |
| open cones | 0.8 | 4 cm |
| long sticks | 0.8 | up to 5.5 cm |
| worn dark cones | the weaker one | as most |

Its rim lies at the needle tips. It ends 3.5 m from the eye. It must not cross what is sunk in the needles.
Luke's scale: the logs' first shadows were too intense and came down by a third (V652, V653).

## 8. Checks in this step

`scripts/place_checks.zsh` runs them, each planted fault first. What they mean: `forest-floor-check/references/tests.md`. After **any** change of the laying all of them run again. One planted fault had stopped showing after a new laying, and the test said GREEN to nothing.
