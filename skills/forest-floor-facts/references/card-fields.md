# What each field of a card means

A card is one JSON file. Everything that is a number is an **entry**:

```
{"low": 0.8, "typ": 1.0, "high": 1.8, "unit": "cm", "flag": "measured", "src": "sonh", "at": "ground table, conifer litter"}
```

- **Every entry but a gap has `src` and `at`.** A number we chose ourselves has `"src": "ours"`, and is always `guessed`.
- `typ` is the number to work with. With only `low` and `high`, the scripts take the middle between them.
- `src` is the short name of a source in `sources`. More than one: `["a", "b"]`. `at` says where in it.
- A colour has `"rgb": [r, g, b]`, and `typ` is then its light level, 0 to 255, measured as light. The check works it out again.
- A gap: `{"unit": "cm", "flag": "not found", "looked": "where", "until_then": "what happens now"}`.
- Units allowed: the list `UNITS` in `scripts/facts_check.py`. No inches, no pounds.
- A digit is allowed in `note`, `at`, `basis` and other explaining fields only.

| Part | Holds |
|---|---|
| `state` | "DRAFT, NOT LOCKED" until Luke's yes. "NOT READY", with the reason, for a parked forest |
| `forest` | name, region, season in the game, age, height above the sea. `shelf`: only for a forest that is not in the game. Who must say yes before anything is built |
| `for_luke` | ten plain lines. `{pieces.hemlock-cone.length}` puts the number in with its unit, `{...\|n}` without. The script adds how sure we are |
| `sources` | short name, what, where (address or file), `read`: opened, or second hand and through whom |
| `trees` | short name, Latin name, `mesh_code` (four letters, as in the forest file: PSME, TSHE, THPL), how many on a hectare, height, `drops` |
| `layers` | what covers the ground, in % and cm |
| `nature` | sticks (metres on a square metre, three thicknesses: to 6 mm, 6 to 25 mm, 25 to 76 mm), logs (pieces on 10 x 10 m), stones |
| `fall` | what comes down on a square metre in a year, in grams or in pieces. Good for "more or less than the other forest". It is never the amount that lies there |
| `pieces` | one block for each thing, see below. Things we do NOT lay are listed too, with `why_not` |
| `rules` | which rules of `where-to-look.md`, part 5, hold here. `strength` = how strongly. `laying` = which rule of the laying tool it feeds: `log`, `hollow`, `uneven`, or `none`. **The card's strength is the one that counts,** not the number in `laying.md`. `none` = true, but the tool has no such rule. `note` says what happens to it |
| `never` | look-alikes and other things that never go in |
| `files` | every file from outside, see below |
| `game` | names in the forest file, eye height, light picture, limits. Comes from the forest file, never from memory |

## One piece

| Field | Means |
|---|---|
| `recipe` | twig, stick, cone, flake, wood, needles, leaf, stone or moss. The recipe itself stands in `forest-floor-build/references/pieces.md`. Leaf has a trial tool, no numbers (`pieces.md`, part leaves). Stone and moss have no recipe yet |
| `recipe_state` | `none` = no numbers in `pieces.md`. `written` = numbers, but nobody has built it. `built` = made and passed; `recipe_note` then says when, and where the proof lies |
| `from_trees` | the trees it comes from. Never empty |
| `laid` | true or false. False needs `why_not` |
| `length`, `thickness` | true size. Thickness of a flake = how thick, not how wide |
| `count_nature` | what lies there in nature, on a square metre. Not what falls in a year |
| `count_laid` | what we lay on a square metre **where the thing is at its full amount**: near enough to its tree, off the logs, not at an edge. The check multiplies it by the floor that is open to it (`forest-floor-check`, `tests.md`, part 5) |
| `count_on_moss` | the same on moss, if it differs there |
| `near_trunk` | more of it right at big trunks: `tree`, `trees_over` (only trunks higher than this in the forest file), `within` (metres from the trunk), `count` (the amount there). Only the laying tool uses it. Old growth: 22 flakes within 1 m of a fir over 40 m |
| `only_near_log` | it lies only this near to a log |
| `spread` | for each tree: `full` = full amount up to here, `none` = nothing beyond. Metres from the trunk. `between` says what lies between the two: `half` the amount, `fewer and fewer` (a straight line from the full amount to nothing), or `nothing` if both are the same. A laid thing without a spread is a fault. **`trees_over`** (only if it is needed): an entry in metres. Only trunks higher than this in the forest file count for this thing. The young forest needs it: its hemlock cones come only from hemlocks over 15 m. The laying tool must read it, and that tool is not written yet. `floor_plan.py` reads neither this nor `near_trunk`, so it counts a little too many of the first and too few of the second. The check does not know the names of fields in `spread`: spell this one exactly |
| `sunk`, `sunk_old` | how much of its thickness is in the ground |
| `colours` | one entry for each part. `off` says where it comes from: the id of a file with Luke's yes; `own` = our own choice, then it is `guessed`, source `ours`, and Luke is told; `source` = a colour in a paper; `card:<id>` = another forest's colour, only with a row of Luke's that names both forests and the colours. The number of that row goes into a field `yes` beside the colour. None of these: it is a gap, and painting stops. A gap's `until_then` never says what happens if nobody answers |
| `detail` | what the recipe needs beyond size: number and size of the scales, how many are old, worn or bare |
| `made_from` | files it wears. Each needs a V-number, or the check fails. Empty = nothing from outside, painted by script from the card's colours |

`length` and `thickness`: no piece is ever laid smaller than `low` or larger than `high`.

## One file

| Field | Means |
|---|---|
| `licence` | **word for word** one of these, or the file cannot get a yes: `CC0, read on its own page`; `CC0 1.0, read on its own page`; `public domain, read on its own page`; `released into the public domain worldwide, read on its own page`; `his own` (Luke's photos). Anything else: write what you saw. It then stays a candidate, or `not usable` |
| `used_for` | the one use. For a file with a yes: **word for word as it stands in Luke's row** |
| `of_tree` | the tree the picture shows, by its short name in `trees`, or `none`. A picture of one tree dresses only things of that tree alone. A picture without a tree never dresses a cone, a flake, a needle or a leaf |
| `yes` | a V-number alone, or `not asked`, `asked`, `no`, `not usable`. Other words go into `yes_note` |
| `yes_for` | the ids of the cards that yes was given for. V619 and V629 are for old growth only. V619 even only for the first patch: he is asked again before a second place or the whole floor |
| `yes_words` | this file's own name, as Luke's row writes it. It must stand in `where` or `id` too (a space and a low line count as the same). `check` looks the row up in the board's decisions. `--decisions FILE` names another file |

## `game`, for the later steps

| Field | Means |
|---|---|
| `floor_meshes`, `log_meshes`, `trunk_meshes`, `not_trunks` | names or beginnings of names in the forest file |
| `log_over` | a joined part of `log_meshes` this long or longer is a **log**. Everything shorter is a **loose bit**: it pulls nothing to it and lies there like the floor. Measured on the forest's own file. Old growth: 1 m, because its bits end under 0.8 m and its logs begin over 1.5 m |
| `eye_height` | the eye over the floor at a standing place |
| `light_picture_side` | how many metres of floor the light picture covers |
| `light_floor`, `light_level` | which floor sets the level, and how light its picture is on average, 0 to 255, measured as light (`where-to-look.md`, part 6). **Take the floor that lay beside the things in the photo you took the colours from.** In both cards that is the needle floor. On a spruce floor with much moss it still is: the moss is painted, the things are judged against needles |
| `free_triangles` | what the forest may still draw: the cap of a forest file, 1,488,000, less what this forest's file holds. The build rounds it down to a full hundred. That is the limit, and it goes into the forest's own JSON. A borrowed one is a stand-in and no pass |
| `near_log_share` | how much of the patch lies near enough to a log for rotten wood: within the wood's own `only_near_log`. That is half a metre in old growth. The young forest's wood lies within 1 m, so its share is counted at 1 m. Loose bits do not count: with them it would be 89 % in old growth, not 17 |
| `moss_share` | how much of the patch is moss. Both are counted on a grid of 10 cm by the laying tool (`place measure`). Until that exists, a script of our own counts them on the forest file. Off by more than 2 later: change the card and make the plan file again |
| `phone_pictures`, `phone_memory` | what this forest does on Luke's phone **without** the new floor. The stops on the phone are counted from them (`forest-floor-check`, `tests.md`, part 4) |
| `forest_file`, `standing_file`, `places_file` | the three files the laying tool reads beside the card and the shapes |
| `standing_places`, `spots` | how many. **Never where** |
