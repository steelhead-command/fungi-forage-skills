# Dead leaves and fern fronds

**State: a trial on the Mac's drawing table, 28 Dec 2026.** [DONE HERE as a trial: `B/RESULT-W1293.md`] Luke wants dead fern fronds AND maple leaves in old growth (V668), a few brown maple leaves in new growth later (V669). Leaves need texture and shadow (V663). In the game: [OPEN], card W1294, step 2.

## First an audit, worst first

Count every flat thing on the old floor by kind: how many, how near, form, shade, does it belong in this forest? In old growth the faults were: 18 paper maple leaves, 340 pointed bark ovals that read as leaves, over 700 smooth lumps for cones, 2,811 zigzag fronds of one brown. The list with counts is the best start of the work. Tool: `B/sheets/W1293/tools/audit.py`.

## How a good leaf is made

- **Its own form and its own picture, by script, without a photo.** Maple: rolled lobes, main and side veins, fine net, spots of rot, pale underside with raised veins, a thin edge, a stalk. Frond: bent stem, about 60 withered leaflets that curl and hang.
- **Three forms of one picture** were enough for nine leaves.
- **Colour away from every mushroom of the forest.** Measure it (Lab, middle values): 12 or less looks alike. The maple leaf lies 50 to 63 from the golden chanterelle and 22 to 34 from the false one. Yellow maple leaves look like chanterelles: never.
- **Few.** By weight broad leaves are 2.2 % of what falls in such a forest.
- **Dead fern fronds stay fixed to their plant** in nature. Let the new ones take place and direction of the old flat ones; only a few may lie loose.

## Shade: painted into the ground's light picture

Two ways were tried.

| | Shade sheets | Shade in the light picture |
|---|---|---|
| Triangles, draw calls | nearly all of the 10,600 to 15,900 triangles in new growth's first round | 0 and 0 |
| Look | grey over sunlit needles, a little blue | a little warmer than the ground, right |
| Drawback | cost | **fixed to its place.** If a piece moves or is left out, its shade stays. So the light picture is packed again after the very last change |

Taken: the second. In the shade 72 to 78 % of the light is left in the middle, about 40 % in the darkest twentieth. Packing the light picture again also moved dots away from the shade by 5 to 10 steps of 255. [OPEN: must be mended or accepted]

## Cost, counted

| Old growth | Today | With fronds |
|---|---|---|
| Standing, two views | 31,155 and 32,317 triangles, 48 and 47 calls | 32,631 and 35,789; 51 and 49 |
| Close by | 19,252; 43 | 22,549; 45 |
| Fullest view | 37,561; 62 | 42,691; 65 |

These counts are of the trial's own way and lie over the laying tool's limits (29,800 and 40). How they fit together is [OPEN].

## Commands (trial)

    cd <scratch with src/ and tex/ as in B/sheets/W1293/tools>
    python3 src/leaf.py <in floor folder> <out floor folder>     # adds a second square under the set's picture, 1024 x 2048, and our shapes behind the set's
    python3 src/lay.py D1S1 <out floor folder>                   # trial laying: DOES NOT KNOW THE SPOTS
    <Blender's python> src/hide.py D1S1 <out stand folder>       # old flat things sunk 6 m, only in a copy

They expect `src/` and `tex/` in the folder one stands in, and know only D1S1 and D1S2.

**Never put the trial's laying into the game.** Leaves and fronds must go through `place lay`, which keeps every spot free and gives them twins. A new kind there needs its shapes in the set, its line on the card with a tree, its seat rule and its line in the checks. [ONLY THOUGHT OUT until W1294 has done it]

## A forest of leaf trees

Never tried. A closed carpet of leaves is a ground picture (`ground-layers.md`, with leaves in place of needles), with some real leaves on top. [ONLY THOUGHT OUT]
